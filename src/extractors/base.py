from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import tiktoken


class BaseExtractor(ABC):
    """Base class for all data source extractors."""

    def __init__(self, source_path: str):
        self.source_path = Path(source_path) if source_path else None
        self.encoding = tiktoken.get_encoding("cl100k_base")

    @abstractmethod
    def extract_conversations(self) -> List[Dict[str, Any]]:
        """
        Extract conversations from the data source.

        Returns:
            List of conversation dictionaries with structure:
            {
                'source_id': str,
                'title': str,
                'created_at': datetime,
                'updated_at': datetime,
                'project': Optional[str],
                'messages': List[{
                    'role': str,  # 'user' or 'assistant'
                    'content': str,
                    'timestamp': datetime,
                    'sequence_number': int
                }],
                'metadata': Dict[str, str]
            }
        """
        pass

    def count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken."""
        try:
            return len(self.encoding.encode(text))
        except Exception:
            # Fallback to rough estimation
            return len(text) // 4

    def truncate_content(self, content: str, max_lines: int = 100) -> tuple[str, bool]:
        """
        Truncate content to specified number of lines from the end.

        Returns:
            Tuple of (preview_content, is_truncated)
        """
        lines = content.split('\n')
        if len(lines) <= max_lines:
            return content, False

        # Take last max_lines
        truncated = '\n'.join(lines[-max_lines:])
        return f"[...{len(lines) - max_lines} lines truncated...]\n\n{truncated}", True

    def extract_project_name(self, path: Path) -> Optional[str]:
        """Extract project name from path if possible."""
        # Try to find a reasonable project name from the path
        parts = path.parts
        for i, part in enumerate(parts):
            if part in ['projects', 'repos', 'code', 'workspace']:
                if i + 1 < len(parts):
                    return parts[i + 1]
        return None
