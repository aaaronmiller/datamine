import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseExtractor


class OpenAIExtractor(BaseExtractor):
    """Extract conversations from OpenAI export data."""

    def extract_conversations(self) -> List[Dict[str, Any]]:
        """Extract conversations from OpenAI export format."""
        conversations = []

        if not self.source_path or not self.source_path.exists():
            return conversations

        # OpenAI exports are typically in conversations.json
        export_files = [
            self.source_path / "conversations.json",
            self.source_path / "chat.json",
        ]

        # Also check for individual conversation files
        json_files = list(self.source_path.glob("**/*.json"))

        for export_file in export_files + json_files:
            if not export_file.exists():
                continue

            try:
                with open(export_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Handle array of conversations
                if isinstance(data, list):
                    for conv_data in data:
                        conv = self._parse_conversation(conv_data, export_file)
                        if conv:
                            conversations.append(conv)
                # Handle single conversation
                elif isinstance(data, dict):
                    # Check if it's a container with conversations
                    if 'conversations' in data:
                        for conv_data in data['conversations']:
                            conv = self._parse_conversation(conv_data, export_file)
                            if conv:
                                conversations.append(conv)
                    else:
                        conv = self._parse_conversation(data, export_file)
                        if conv:
                            conversations.append(conv)
            except Exception as e:
                print(f"Error parsing {export_file}: {e}")
                continue

        return conversations

    def _parse_conversation(self, data: Dict[str, Any], source_file: Path) -> Dict[str, Any]:
        """Parse a single OpenAI conversation."""
        # Extract conversation ID
        conv_id = data.get('id') or data.get('conversation_id') or source_file.stem

        # Extract title
        title = data.get('title', 'Untitled Conversation')

        # Extract timestamps
        create_time = data.get('create_time') or data.get('created_at')
        update_time = data.get('update_time') or data.get('updated_at')

        created_at = self._parse_timestamp(create_time)
        updated_at = self._parse_timestamp(update_time) or created_at

        # Extract messages
        messages = []
        sequence_num = 0

        # OpenAI format: mapping or array of messages
        mapping = data.get('mapping', {})
        if mapping:
            # Build conversation tree and flatten
            messages = self._flatten_message_tree(mapping)
        else:
            # Try direct message array
            msg_array = data.get('messages', [])
            for msg_data in msg_array:
                msg = self._parse_message(msg_data, sequence_num)
                if msg:
                    messages.append(msg)
                    sequence_num += 1

        if not messages:
            return None

        return {
            'source_id': conv_id,
            'title': title,
            'created_at': created_at,
            'updated_at': updated_at,
            'project': None,
            'messages': messages,
            'metadata': {
                'file_path': str(source_file),
                'source_format': 'openai_export',
                'model': data.get('model', 'unknown')
            }
        }

    def _flatten_message_tree(self, mapping: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Flatten OpenAI's tree-based message structure."""
        messages = []

        # Find root node
        root_id = None
        for node_id, node in mapping.items():
            if node.get('parent') is None or node.get('parent') == '':
                root_id = node_id
                break

        if not root_id:
            return messages

        # Traverse tree depth-first
        def traverse(node_id: str, sequence_num: int = 0):
            if node_id not in mapping:
                return sequence_num

            node = mapping[node_id]
            message_data = node.get('message')

            if message_data:
                msg = self._parse_message(message_data, sequence_num)
                if msg:
                    messages.append(msg)
                    sequence_num += 1

            # Process children
            children = node.get('children', [])
            for child_id in children:
                sequence_num = traverse(child_id, sequence_num)

            return sequence_num

        traverse(root_id)
        return messages

    def _parse_message(self, msg_data: Dict[str, Any], sequence_num: int) -> Dict[str, Any]:
        """Parse a single message."""
        if not msg_data:
            return None

        author_role = msg_data.get('author', {}).get('role', 'user')
        role = 'user' if author_role == 'user' else 'assistant'

        # Extract content
        content = msg_data.get('content', {})
        if isinstance(content, dict):
            parts = content.get('parts', [])
            if parts:
                content_text = '\n'.join(str(p) for p in parts if p)
            else:
                content_text = str(content.get('text', ''))
        elif isinstance(content, str):
            content_text = content
        else:
            content_text = str(content)

        if not content_text.strip():
            return None

        # Parse timestamp
        create_time = msg_data.get('create_time') or msg_data.get('timestamp')
        timestamp = self._parse_timestamp(create_time) or datetime.utcnow()

        return {
            'role': role,
            'content': content_text,
            'timestamp': timestamp,
            'sequence_number': sequence_num
        }

    def _parse_timestamp(self, ts) -> datetime:
        """Parse various timestamp formats."""
        if not ts:
            return datetime.utcnow()

        try:
            if isinstance(ts, (int, float)):
                return datetime.fromtimestamp(ts)
            elif isinstance(ts, str):
                return datetime.fromisoformat(ts.replace('Z', '+00:00'))
        except:
            pass

        return datetime.utcnow()
