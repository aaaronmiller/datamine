from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, desc, func
from datetime import datetime
from pathlib import Path

from src.models import Conversation, Message, Tag, ConversationMetadata, SyncLog, SearchIndex
from src.extractors import ClaudeCodeExtractor, OpenAIExtractor, AnthropicExtractor, GeminiExtractor
from src.vector_store import VectorStore
from src.nlp_processor import NLPProcessor
from src.config import settings


class DataMineService:
    """Main service for managing conversation data."""

    def __init__(self, db: Session):
        self.db = db
        self.vector_store = VectorStore()
        self.nlp = NLPProcessor()

    def sync_source(self, source: str, source_path: str) -> Dict[str, Any]:
        """
        Sync conversations from a data source.

        Args:
            source: Source type (claude_code, openai, anthropic, gemini)
            source_path: Path to source data

        Returns:
            Sync statistics
        """
        # Create sync log
        sync_log = SyncLog(
            source=source,
            started_at=datetime.utcnow(),
            status='running'
        )
        self.db.add(sync_log)
        self.db.commit()

        try:
            # Get appropriate extractor
            extractor = self._get_extractor(source, source_path)
            if not extractor:
                raise ValueError(f"Unknown source: {source}")

            # Extract conversations
            conversations = extractor.extract_conversations()

            items_processed = 0
            items_added = 0
            items_updated = 0

            # Process each conversation
            for conv_data in conversations:
                items_processed += 1

                # Check if conversation already exists
                existing = self.db.query(Conversation).filter(
                    Conversation.source == source,
                    Conversation.source_id == conv_data['source_id']
                ).first()

                if existing:
                    # Update existing conversation
                    self._update_conversation(existing, conv_data)
                    items_updated += 1
                else:
                    # Create new conversation
                    self._create_conversation(source, conv_data)
                    items_added += 1

                # Commit periodically
                if items_processed % 10 == 0:
                    self.db.commit()

            self.db.commit()

            # Update sync log
            sync_log.completed_at = datetime.utcnow()
            sync_log.status = 'completed'
            sync_log.items_processed = items_processed
            sync_log.items_added = items_added
            sync_log.items_updated = items_updated
            self.db.commit()

            return {
                'status': 'completed',
                'items_processed': items_processed,
                'items_added': items_added,
                'items_updated': items_updated
            }

        except Exception as e:
            sync_log.completed_at = datetime.utcnow()
            sync_log.status = 'failed'
            sync_log.error_message = str(e)
            self.db.commit()
            raise

    def _get_extractor(self, source: str, source_path: str):
        """Get the appropriate extractor for a source."""
        extractors = {
            'claude_code': ClaudeCodeExtractor,
            'openai': OpenAIExtractor,
            'anthropic': AnthropicExtractor,
            'gemini': GeminiExtractor
        }

        extractor_class = extractors.get(source)
        if extractor_class:
            return extractor_class(source_path)
        return None

    def _create_conversation(self, source: str, conv_data: Dict[str, Any]) -> Conversation:
        """Create a new conversation from extracted data."""
        # Create conversation
        conversation = Conversation(
            source=source,
            source_id=conv_data['source_id'],
            title=conv_data['title'],
            created_at=conv_data['created_at'],
            updated_at=conv_data['updated_at'],
            project=conv_data.get('project')
        )
        self.db.add(conversation)
        self.db.flush()

        # Add messages
        messages_to_index = []
        for msg_data in conv_data['messages']:
            msg = self._create_message(conversation.id, msg_data)
            messages_to_index.append(msg)

        # Add metadata
        for key, value in conv_data.get('metadata', {}).items():
            metadata = ConversationMetadata(
                conversation_id=conversation.id,
                key=key,
                value=value
            )
            self.db.add(metadata)

        # Extract and add tags
        tags = self.nlp.extract_tags(conv_data)
        for tag_data in tags:
            tag = self._get_or_create_tag(tag_data['name'], tag_data['category'])
            if tag not in conversation.tags:
                conversation.tags.append(tag)

        self.db.flush()

        # Index messages for semantic search
        self._index_messages(messages_to_index)

        return conversation

    def _update_conversation(self, conversation: Conversation, conv_data: Dict[str, Any]):
        """Update an existing conversation."""
        conversation.title = conv_data['title']
        conversation.updated_at = conv_data['updated_at']

        # For simplicity, we'll clear and re-add messages
        # In production, you might want to diff and update only changed messages
        for msg in conversation.messages:
            self.vector_store.delete_message(msg.id)

        self.db.query(Message).filter(Message.conversation_id == conversation.id).delete()
        self.db.flush()

        # Add updated messages
        messages_to_index = []
        for msg_data in conv_data['messages']:
            msg = self._create_message(conversation.id, msg_data)
            messages_to_index.append(msg)

        self.db.flush()
        self._index_messages(messages_to_index)

    def _create_message(self, conversation_id: int, msg_data: Dict[str, Any]) -> Message:
        """Create a message."""
        content = msg_data['content']
        token_count = len(content) // 4  # Rough estimate

        # Determine if we should truncate
        if settings.truncate_long_responses and len(content) > settings.short_response_threshold:
            lines = content.split('\n')
            if len(lines) > settings.truncate_to_lines:
                preview = '\n'.join(lines[-settings.truncate_to_lines:])
                preview = f"[...{len(lines) - settings.truncate_to_lines} lines truncated...]\n\n{preview}"
            else:
                preview = content
        else:
            preview = content

        message = Message(
            conversation_id=conversation_id,
            role=msg_data['role'],
            content=content,
            content_preview=preview,
            full_content_stored=True,
            token_count=token_count,
            timestamp=msg_data['timestamp'],
            sequence_number=msg_data['sequence_number']
        )
        self.db.add(message)
        return message

    def _index_messages(self, messages: List[Message]):
        """Index messages in vector store."""
        if not messages:
            return

        # Prepare data for batch indexing
        message_ids = []
        contents = []
        metadatas = []

        for msg in messages:
            message_ids.append(msg.id)
            contents.append(msg.content)
            metadatas.append({
                'conversation_id': msg.conversation_id,
                'role': msg.role,
                'timestamp': msg.timestamp.isoformat()
            })

        # Batch add to vector store
        self.vector_store.add_messages_batch(message_ids, contents, metadatas)

        # Record in search index
        for msg_id in message_ids:
            search_idx = SearchIndex(
                message_id=msg_id,
                embedding_model=settings.embedding_model,
                last_indexed=datetime.utcnow()
            )
            self.db.add(search_idx)

    def _get_or_create_tag(self, name: str, category: str) -> Tag:
        """Get or create a tag."""
        tag = self.db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            tag = Tag(name=name, category=category, auto_generated=True)
            self.db.add(tag)
            self.db.flush()
        return tag

    def search_conversations(
        self,
        query: Optional[str] = None,
        source: Optional[str] = None,
        project: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Conversation]:
        """Search conversations with various filters."""
        q = self.db.query(Conversation)

        # Apply filters
        if source:
            q = q.filter(Conversation.source == source)

        if project:
            q = q.filter(Conversation.project == project)

        if tags:
            q = q.join(Conversation.tags).filter(Tag.name.in_(tags))

        if query:
            # Simple text search in title
            q = q.filter(Conversation.title.contains(query))

        # Order and paginate
        q = q.order_by(desc(Conversation.updated_at))
        q = q.limit(limit).offset(offset)

        return q.all()

    def semantic_search(
        self,
        query: str,
        limit: int = 10,
        source: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Perform semantic search on message content."""
        # Build metadata filter
        where = {}
        if source:
            where['source'] = source

        # Search vector store
        results = self.vector_store.search(query, n_results=limit, where=where if where else None)

        # Enrich with database data
        enriched_results = []
        for result in results:
            message = self.db.query(Message).get(result['message_id'])
            if message:
                enriched_results.append({
                    'message': message,
                    'conversation': message.conversation,
                    'distance': result['distance'],
                    'relevance': 1 - result['distance']  # Convert distance to similarity
                })

        return enriched_results

    def get_conversation(self, conversation_id: int) -> Optional[Conversation]:
        """Get a conversation by ID."""
        return self.db.query(Conversation).get(conversation_id)

    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics."""
        total_conversations = self.db.query(func.count(Conversation.id)).scalar()
        total_messages = self.db.query(func.count(Message.id)).scalar()
        total_user_messages = self.db.query(func.count(Message.id)).filter(Message.role == 'user').scalar()

        sources = self.db.query(
            Conversation.source,
            func.count(Conversation.id)
        ).group_by(Conversation.source).all()

        projects = self.db.query(
            Conversation.project,
            func.count(Conversation.id)
        ).filter(Conversation.project.isnot(None)).group_by(Conversation.project).all()

        return {
            'total_conversations': total_conversations,
            'total_messages': total_messages,
            'total_user_prompts': total_user_messages,
            'sources': {source: count for source, count in sources},
            'top_projects': [{'name': proj, 'count': count} for proj, count in projects[:10]],
            'vector_store': self.vector_store.get_stats()
        }
