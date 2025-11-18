# Datamine

A comprehensive AI conversation mining tool that extracts, stores, and enables powerful searching across your AI model interactions from multiple sources including Claude Code, OpenAI, Anthropic, and Google Gemini.

## Features

- **Multi-Source Data Extraction**: Import conversations from Claude Code, OpenAI, Anthropic Claude, and Google Gemini
- **Semantic Search**: AI-powered semantic search using vector embeddings to find relevant conversations by meaning, not just keywords
- **SQL Search**: Traditional database queries with filters for source, project, tags, and more
- **Automatic Metadata Extraction**: NLP-based tagging and categorization of conversations by topic, technology, programming language, and project
- **Response Truncation**: Intelligent handling of long responses with configurable truncation and full content storage
- **Auto-Sync**: Scheduled synchronization to automatically import new conversations
- **Modern Web Interface**: React-based UI for browsing, searching, and exploring your conversation history
- **RESTful API**: FastAPI backend with comprehensive endpoints for integration

## Architecture

### Backend
- **FastAPI**: High-performance async API server
- **SQLAlchemy**: ORM for conversation and metadata storage
- **ChromaDB**: Vector database for semantic search
- **Sentence Transformers**: Embedding generation for semantic similarity
- **spaCy**: NLP processing for metadata extraction

### Frontend
- **React 18**: Modern UI framework
- **Vite**: Fast build tool and dev server
- **TailwindCSS**: Utility-first CSS framework
- **React Query**: Data fetching and caching
- **React Router**: Client-side routing

### Database Schema
- **Conversations**: Main conversation threads with source tracking
- **Messages**: Individual user prompts and AI responses
- **Tags**: Auto-generated and manual tags for categorization
- **Metadata**: Flexible key-value storage for additional data
- **Vector Embeddings**: Semantic search index

## Installation

### Prerequisites
- Python 3.9+
- Node.js 18+
- 4GB+ RAM recommended (for embedding models)

### Backend Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd datamine
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Download spaCy language model:
```bash
python -m spacy download en_core_web_sm
```

5. Create environment configuration:
```bash
cp .env.example .env
```

6. Edit `.env` and configure your data source paths:
```env
# Database
DATABASE_URL=sqlite:///./datamine.db
VECTOR_DB_PATH=./chroma_db

# Data Sources
CLAUDE_CODE_DIR=/path/to/.claude_code
OPENAI_EXPORT_DIR=/path/to/openai/exports
ANTHROPIC_EXPORT_DIR=/path/to/anthropic/exports
GEMINI_EXPORT_DIR=/path/to/gemini/exports

# Sync Settings
AUTO_SYNC_ENABLED=true
SYNC_INTERVAL_HOURS=24
```

7. Initialize the database:
```bash
python main.py setup
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

### Command Line Interface

#### Initialize Database
```bash
python main.py setup
```

#### Sync Data Sources
```bash
# Sync Claude Code conversations
python main.py sync claude_code /path/to/.claude_code

# Sync OpenAI export
python main.py sync openai /path/to/openai/export

# Sync Anthropic export
python main.py sync anthropic /path/to/anthropic/export

# Sync Gemini export
python main.py sync gemini /path/to/gemini/export
```

#### View Statistics
```bash
python main.py stats
```

#### Start API Server
```bash
python main.py server
```

Server will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

#### Start Auto-Sync Scheduler
```bash
python main.py scheduler
```

This runs as a background service that automatically syncs configured sources at regular intervals.

### Web Interface

1. Start the backend server:
```bash
python main.py server
```

2. In another terminal, start the frontend:
```bash
cd frontend
npm run dev
```

3. Open your browser to `http://localhost:3000`

#### Dashboard
View overall statistics about your conversation data including:
- Total conversations and messages
- User prompt count
- Source breakdown
- Top projects

#### Conversations
Browse all conversations with filters:
- Search by title or content
- Filter by source (Claude Code, OpenAI, etc.)
- Filter by project
- Filter by tags

#### Conversation Detail
View full conversation thread with:
- All messages in chronological order
- User prompts and AI responses
- Metadata and tags
- Token counts
- Expandable full message content

#### Semantic Search
Perform AI-powered searches:
- Enter natural language queries
- Find semantically similar conversations
- Results ranked by relevance
- View matching message excerpts

#### Sync
Manually trigger syncs:
- Select data source
- Specify source path
- View sync progress and results

## Data Export Guides

### Claude Code
Claude Code sessions are typically stored in your home directory:
```bash
~/.claude_code
~/Library/Application Support/Claude Code
```

### OpenAI
1. Go to https://chat.openai.com
2. Click your profile → Settings
3. Navigate to Data Controls
4. Click "Export data"
5. Download and extract the ZIP file

### Anthropic
1. Log in to your Anthropic account
2. Go to Settings
3. Request data export
4. Download the provided export file

### Google Gemini
1. Go to https://takeout.google.com
2. Deselect all, then select only "Gemini"
3. Create export
4. Download and extract the archive

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | SQLite database path | `sqlite:///./datamine.db` |
| `VECTOR_DB_PATH` | ChromaDB storage path | `./chroma_db` |
| `API_HOST` | API server host | `0.0.0.0` |
| `API_PORT` | API server port | `8000` |
| `CLAUDE_CODE_DIR` | Claude Code data directory | - |
| `OPENAI_EXPORT_DIR` | OpenAI export directory | - |
| `ANTHROPIC_EXPORT_DIR` | Anthropic export directory | - |
| `GEMINI_EXPORT_DIR` | Gemini export directory | - |
| `AUTO_SYNC_ENABLED` | Enable automatic syncing | `true` |
| `SYNC_INTERVAL_HOURS` | Hours between auto-syncs | `24` |
| `SHORT_RESPONSE_THRESHOLD` | Characters before truncation | `500` |
| `TRUNCATE_TO_LINES` | Lines to keep when truncating | `100` |
| `EMBEDDING_MODEL` | Sentence transformer model | `sentence-transformers/all-MiniLM-L6-v2` |

### Response Truncation

The system intelligently handles long responses:
- Responses under threshold are stored in full for preview
- Long responses are truncated to last N lines for preview
- Full content is always stored and retrievable
- Configurable thresholds and truncation sizes

## API Documentation

Full API documentation is available at `http://localhost:8000/docs` when the server is running.

### Key Endpoints

#### GET /api/stats
Get overall statistics

#### POST /api/sync
Sync a data source
```json
{
  "source": "claude_code",
  "source_path": "/path/to/data"
}
```

#### POST /api/conversations/search
Search conversations with filters
```json
{
  "query": "search text",
  "source": "openai",
  "project": "my-project",
  "tags": ["python", "api"],
  "limit": 20,
  "offset": 0
}
```

#### GET /api/conversations/{id}
Get conversation details

#### POST /api/search/semantic
Semantic search
```json
{
  "query": "how to implement authentication",
  "limit": 10,
  "source": "claude_code"
}
```

## Development

### Running Tests
```bash
pytest
```

### Building Frontend for Production
```bash
cd frontend
npm run build
```

### Code Structure
```
datamine/
├── src/
│   ├── api.py              # FastAPI application
│   ├── config.py           # Configuration management
│   ├── database.py         # Database connection
│   ├── models.py           # SQLAlchemy models
│   ├── services.py         # Business logic
│   ├── vector_store.py     # ChromaDB integration
│   ├── nlp_processor.py    # NLP and tagging
│   ├── sync_scheduler.py   # Auto-sync service
│   └── extractors/
│       ├── base.py         # Base extractor class
│       ├── claude_code.py  # Claude Code extractor
│       ├── openai.py       # OpenAI extractor
│       ├── anthropic.py    # Anthropic extractor
│       └── gemini.py       # Gemini extractor
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── api/            # API client
│   └── package.json
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
└── README.md
```

## Performance Considerations

### Storage Estimates
Based on your usage of 50M tokens/day in coding:
- Average user prompt: ~200 tokens (~800 bytes)
- Average response: ~5K tokens (~20KB)
- With 100 conversations/day: ~2MB/day
- With metadata and embeddings: ~5MB/day
- Annual storage: ~1.8GB

### Semantic Search
- First search may be slow (model loading)
- Subsequent searches are fast (~100ms)
- Embedding generation is batched for efficiency
- Results cached for common queries

### Scaling
- SQLite works well up to 100K conversations
- For larger datasets, migrate to PostgreSQL
- ChromaDB scales to millions of vectors
- Frontend pagination handles large result sets

## Troubleshooting

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Database Locked
If using SQLite, ensure only one process accesses the database at a time.

### Out of Memory
Reduce batch size for embedding generation or upgrade RAM.

### Slow Semantic Search
First search loads the model. Subsequent searches are faster.

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Support

For issues and questions, please open a GitHub issue.
