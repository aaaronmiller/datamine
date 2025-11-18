import re
from typing import List, Dict, Set, Optional
from collections import Counter


class NLPProcessor:
    """Process conversations to extract metadata and tags."""

    def __init__(self):
        """Initialize NLP processor."""
        # Common programming languages
        self.languages = {
            'python', 'javascript', 'typescript', 'java', 'c++', 'c#', 'ruby',
            'go', 'rust', 'php', 'swift', 'kotlin', 'scala', 'r', 'matlab',
            'sql', 'html', 'css', 'shell', 'bash', 'powershell'
        }

        # Common frameworks and libraries
        self.frameworks = {
            'react', 'vue', 'angular', 'django', 'flask', 'fastapi', 'express',
            'spring', 'rails', 'laravel', 'tensorflow', 'pytorch', 'keras',
            'pandas', 'numpy', 'scikit-learn', 'docker', 'kubernetes', 'aws',
            'azure', 'gcp', 'postgresql', 'mongodb', 'redis', 'elasticsearch'
        }

        # Topic keywords
        self.topics = {
            'authentication': ['auth', 'login', 'oauth', 'jwt', 'session', 'token'],
            'database': ['database', 'sql', 'query', 'migration', 'schema', 'orm'],
            'api': ['api', 'endpoint', 'rest', 'graphql', 'request', 'response'],
            'frontend': ['ui', 'component', 'styling', 'layout', 'responsive'],
            'backend': ['server', 'backend', 'service', 'microservice'],
            'testing': ['test', 'unittest', 'integration', 'e2e', 'mock'],
            'deployment': ['deploy', 'ci/cd', 'build', 'release', 'production'],
            'debugging': ['bug', 'error', 'debug', 'fix', 'issue', 'crash'],
            'optimization': ['optimize', 'performance', 'speed', 'cache', 'efficient'],
            'security': ['security', 'vulnerability', 'encrypt', 'sanitize', 'xss', 'injection']
        }

    def extract_tags(self, conversation_data: Dict) -> List[Dict[str, str]]:
        """
        Extract tags from conversation content.

        Returns:
            List of tag dictionaries with 'name' and 'category'
        """
        tags = []
        seen = set()

        # Combine all message content
        all_text = ''
        for msg in conversation_data.get('messages', []):
            all_text += ' ' + msg['content'].lower()

        # Extract programming languages
        for lang in self.languages:
            if re.search(rf'\b{lang}\b', all_text, re.IGNORECASE):
                if lang not in seen:
                    tags.append({'name': lang, 'category': 'language'})
                    seen.add(lang)

        # Extract frameworks/libraries
        for framework in self.frameworks:
            if re.search(rf'\b{framework}\b', all_text, re.IGNORECASE):
                if framework not in seen:
                    tags.append({'name': framework, 'category': 'technology'})
                    seen.add(framework)

        # Extract topics
        for topic, keywords in self.topics.items():
            for keyword in keywords:
                if re.search(rf'\b{keyword}\b', all_text, re.IGNORECASE):
                    if topic not in seen:
                        tags.append({'name': topic, 'category': 'topic'})
                        seen.add(topic)
                    break

        # Extract project if available
        if conversation_data.get('project'):
            project = conversation_data['project']
            if project not in seen:
                tags.append({'name': project, 'category': 'project'})
                seen.add(project)

        # Extract common technical terms (simple keyword extraction)
        technical_terms = self._extract_technical_terms(all_text)
        for term in technical_terms[:5]:  # Limit to top 5
            if term not in seen:
                tags.append({'name': term, 'category': 'keyword'})
                seen.add(term)

        return tags

    def _extract_technical_terms(self, text: str) -> List[str]:
        """Extract potential technical terms from text."""
        # Look for camelCase and snake_case identifiers
        pattern = r'\b[a-z]+[A-Z][a-zA-Z]*\b|\b[a-z]+_[a-z_]+\b'
        matches = re.findall(pattern, text)

        # Count occurrences
        counter = Counter(matches)

        # Return most common terms
        return [term for term, count in counter.most_common(10) if count > 1]

    def extract_summary(self, conversation_data: Dict, max_length: int = 200) -> str:
        """
        Generate a simple summary of the conversation.

        Args:
            conversation_data: Conversation dictionary
            max_length: Maximum length of summary

        Returns:
            Summary string
        """
        messages = conversation_data.get('messages', [])
        if not messages:
            return "Empty conversation"

        # Get first user message
        first_user_msg = None
        for msg in messages:
            if msg['role'] == 'user':
                first_user_msg = msg['content']
                break

        if not first_user_msg:
            return "No user messages"

        # Truncate to max_length
        summary = first_user_msg.replace('\n', ' ').strip()
        if len(summary) > max_length:
            summary = summary[:max_length] + '...'

        return summary

    def detect_project(self, conversation_data: Dict) -> Optional[str]:
        """
        Attempt to detect project name from conversation content.

        Args:
            conversation_data: Conversation dictionary

        Returns:
            Detected project name or None
        """
        # First check if project is already set
        if conversation_data.get('project'):
            return conversation_data['project']

        # Look for project mentions in messages
        all_text = ''
        for msg in conversation_data.get('messages', [])[:3]:  # Check first few messages
            if msg['role'] == 'user':
                all_text += ' ' + msg['content']

        # Look for common project indicators
        patterns = [
            r'(?:project|repo|repository|codebase)\s+(?:called|named)\s+["\']?([a-zA-Z0-9_-]+)',
            r'(?:working on|building|developing)\s+["\']?([a-zA-Z0-9_-]+)',
            r'in\s+(?:the\s+)?([a-zA-Z0-9_-]+)\s+project'
        ]

        for pattern in patterns:
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                return match.group(1)

        return None
