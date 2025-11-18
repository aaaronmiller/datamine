import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseExtractor


class ClaudeCodeExtractor(BaseExtractor):
    """Extract conversations from Claude Code history."""

    def extract_conversations(self) -> List[Dict[str, Any]]:
        """Extract conversations from Claude Code session files."""
        conversations = []

        if not self.source_path or not self.source_path.exists():
            return conversations

        # Look for session files in various possible locations
        session_patterns = [
            self.source_path / "**" / "sessions" / "*.json",
            self.source_path / "**" / ".claude_code" / "**" / "*.json",
            self.source_path / "sessions" / "**" / "*.json",
        ]

        session_files = []
        for pattern in session_patterns:
            session_files.extend(self.source_path.glob(str(pattern).replace(str(self.source_path) + "/", "")))

        for session_file in session_files:
            try:
                conv = self._parse_session_file(session_file)
                if conv:
                    conversations.append(conv)
            except Exception as e:
                print(f"Error parsing {session_file}: {e}")
                continue

        return conversations

    def _parse_session_file(self, session_file: Path) -> Dict[str, Any]:
        """Parse a Claude Code session file."""
        with open(session_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Extract messages
        messages = []
        sequence_num = 0

        # Handle different session file formats
        message_list = data.get('messages', []) or data.get('conversation', []) or []

        for msg in message_list:
            role = msg.get('role', 'user')
            content = msg.get('content', '')

            # Handle content that might be a list (multimodal messages)
            if isinstance(content, list):
                text_parts = []
                for part in content:
                    if isinstance(part, dict) and part.get('type') == 'text':
                        text_parts.append(part.get('text', ''))
                    elif isinstance(part, str):
                        text_parts.append(part)
                content = '\n'.join(text_parts)
            elif not isinstance(content, str):
                content = str(content)

            timestamp = msg.get('timestamp')
            if timestamp:
                if isinstance(timestamp, str):
                    try:
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    except:
                        timestamp = datetime.utcnow()
                elif isinstance(timestamp, (int, float)):
                    timestamp = datetime.fromtimestamp(timestamp)
            else:
                timestamp = datetime.utcnow()

            messages.append({
                'role': role,
                'content': content,
                'timestamp': timestamp,
                'sequence_number': sequence_num
            })
            sequence_num += 1

        if not messages:
            return None

        # Extract metadata
        created_at = messages[0]['timestamp'] if messages else datetime.utcnow()
        updated_at = messages[-1]['timestamp'] if messages else created_at

        # Try to extract title from first user message or filename
        title = None
        for msg in messages:
            if msg['role'] == 'user' and msg['content']:
                # Use first 100 chars of first user message
                title = msg['content'][:100].replace('\n', ' ').strip()
                if len(msg['content']) > 100:
                    title += '...'
                break

        if not title:
            title = session_file.stem

        # Extract project from path
        project = self.extract_project_name(session_file)

        return {
            'source_id': str(session_file.relative_to(self.source_path)),
            'title': title,
            'created_at': created_at,
            'updated_at': updated_at,
            'project': project,
            'messages': messages,
            'metadata': {
                'file_path': str(session_file),
                'source_format': 'claude_code_session'
            }
        }
