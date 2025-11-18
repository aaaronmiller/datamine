import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseExtractor


class AnthropicExtractor(BaseExtractor):
    """Extract conversations from Anthropic export data."""

    def extract_conversations(self) -> List[Dict[str, Any]]:
        """Extract conversations from Anthropic export format."""
        conversations = []

        if not self.source_path or not self.source_path.exists():
            return conversations

        # Look for conversation files
        json_files = list(self.source_path.glob("**/*.json"))

        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Handle array of conversations
                if isinstance(data, list):
                    for conv_data in data:
                        conv = self._parse_conversation(conv_data, json_file)
                        if conv:
                            conversations.append(conv)
                # Handle single conversation
                elif isinstance(data, dict):
                    # Check for conversations array
                    if 'conversations' in data:
                        for conv_data in data['conversations']:
                            conv = self._parse_conversation(conv_data, json_file)
                            if conv:
                                conversations.append(conv)
                    else:
                        conv = self._parse_conversation(data, json_file)
                        if conv:
                            conversations.append(conv)
            except Exception as e:
                print(f"Error parsing {json_file}: {e}")
                continue

        return conversations

    def _parse_conversation(self, data: Dict[str, Any], source_file: Path) -> Dict[str, Any]:
        """Parse a single Anthropic conversation."""
        # Extract conversation ID
        conv_id = data.get('uuid') or data.get('id') or source_file.stem

        # Extract name/title
        title = data.get('name') or data.get('title', 'Untitled Conversation')

        # Extract timestamps
        created_at = self._parse_timestamp(data.get('created_at'))
        updated_at = self._parse_timestamp(data.get('updated_at')) or created_at

        # Extract messages from chat_messages
        messages = []
        sequence_num = 0

        chat_messages = data.get('chat_messages', []) or data.get('messages', [])

        for msg_data in chat_messages:
            # Handle text content
            text_content = msg_data.get('text', '')

            # Also check for content array format
            if not text_content:
                content_parts = msg_data.get('content', [])
                if isinstance(content_parts, list):
                    text_parts = []
                    for part in content_parts:
                        if isinstance(part, dict):
                            if part.get('type') == 'text':
                                text_parts.append(part.get('text', ''))
                        elif isinstance(part, str):
                            text_parts.append(part)
                    text_content = '\n'.join(text_parts)
                elif isinstance(content_parts, str):
                    text_content = content_parts

            if not text_content.strip():
                continue

            # Determine role
            sender = msg_data.get('sender', 'user')
            role = 'assistant' if sender == 'assistant' else 'user'

            # Parse timestamp
            msg_time = self._parse_timestamp(msg_data.get('created_at'))

            messages.append({
                'role': role,
                'content': text_content,
                'timestamp': msg_time,
                'sequence_number': sequence_num
            })
            sequence_num += 1

        if not messages:
            return None

        # Extract project from project name field if available
        project = data.get('project')

        return {
            'source_id': conv_id,
            'title': title,
            'created_at': created_at,
            'updated_at': updated_at,
            'project': project,
            'messages': messages,
            'metadata': {
                'file_path': str(source_file),
                'source_format': 'anthropic_export',
                'model': data.get('model', 'claude')
            }
        }

    def _parse_timestamp(self, ts) -> datetime:
        """Parse various timestamp formats."""
        if not ts:
            return datetime.utcnow()

        try:
            if isinstance(ts, (int, float)):
                return datetime.fromtimestamp(ts)
            elif isinstance(ts, str):
                # Handle ISO format
                return datetime.fromisoformat(ts.replace('Z', '+00:00'))
        except:
            pass

        return datetime.utcnow()
