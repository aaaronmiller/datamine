import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseExtractor


class GeminiExtractor(BaseExtractor):
    """Extract conversations from Google Gemini export data."""

    def extract_conversations(self) -> List[Dict[str, Any]]:
        """Extract conversations from Gemini export format."""
        conversations = []

        if not self.source_path or not self.source_path.exists():
            return conversations

        # Look for Gemini export files
        json_files = list(self.source_path.glob("**/*.json"))

        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Handle different export formats
                if isinstance(data, list):
                    for item in data:
                        conv = self._parse_conversation(item, json_file)
                        if conv:
                            conversations.append(conv)
                elif isinstance(data, dict):
                    # Check for nested conversations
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
        """Parse a single Gemini conversation."""
        # Extract ID
        conv_id = data.get('id') or data.get('conversationId') or source_file.stem

        # Extract title
        title = data.get('title') or data.get('name', 'Untitled Conversation')

        # Extract timestamps
        created_at = self._parse_timestamp(data.get('createTime') or data.get('created'))
        updated_at = self._parse_timestamp(data.get('updateTime') or data.get('updated')) or created_at

        # Extract messages
        messages = []
        sequence_num = 0

        # Gemini uses 'turns' or 'messages'
        turns = data.get('turns', []) or data.get('messages', [])

        for turn in turns:
            # Parse user message
            user_content = self._extract_content(turn.get('userMessage') or turn.get('user'))
            if user_content:
                messages.append({
                    'role': 'user',
                    'content': user_content,
                    'timestamp': self._parse_timestamp(turn.get('timestamp')),
                    'sequence_number': sequence_num
                })
                sequence_num += 1

            # Parse model message
            model_content = self._extract_content(turn.get('modelMessage') or turn.get('model') or turn.get('assistant'))
            if model_content:
                messages.append({
                    'role': 'assistant',
                    'content': model_content,
                    'timestamp': self._parse_timestamp(turn.get('timestamp')),
                    'sequence_number': sequence_num
                })
                sequence_num += 1

        # Also handle simple message format
        if not messages:
            simple_messages = data.get('messages', [])
            for msg_data in simple_messages:
                role = msg_data.get('role', 'user')
                content = self._extract_content(msg_data)

                if content:
                    messages.append({
                        'role': 'assistant' if role == 'model' else role,
                        'content': content,
                        'timestamp': self._parse_timestamp(msg_data.get('timestamp')),
                        'sequence_number': sequence_num
                    })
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
                'source_format': 'gemini_export',
                'model': 'gemini'
            }
        }

    def _extract_content(self, message_data) -> str:
        """Extract text content from various message formats."""
        if not message_data:
            return ''

        # Handle string content
        if isinstance(message_data, str):
            return message_data

        if not isinstance(message_data, dict):
            return str(message_data)

        # Try direct text field
        text = message_data.get('text', '')
        if text:
            return text

        # Try content field
        content = message_data.get('content', '')
        if isinstance(content, str):
            return content

        # Handle parts array
        parts = message_data.get('parts', [])
        if parts:
            text_parts = []
            for part in parts:
                if isinstance(part, dict):
                    if 'text' in part:
                        text_parts.append(part['text'])
                elif isinstance(part, str):
                    text_parts.append(part)
            return '\n'.join(text_parts)

        return ''

    def _parse_timestamp(self, ts) -> datetime:
        """Parse various timestamp formats."""
        if not ts:
            return datetime.utcnow()

        try:
            if isinstance(ts, (int, float)):
                # Handle milliseconds
                if ts > 10000000000:
                    ts = ts / 1000
                return datetime.fromtimestamp(ts)
            elif isinstance(ts, str):
                return datetime.fromisoformat(ts.replace('Z', '+00:00'))
        except:
            pass

        return datetime.utcnow()
