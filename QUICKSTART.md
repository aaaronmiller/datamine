# Datamine Quick Start Guide

Get up and running with Datamine in 5 minutes!

## Step 1: Install Dependencies

### Backend
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt

# Download NLP model
python -m spacy download en_core_web_sm
```

### Frontend
```bash
cd frontend
npm install
cd ..
```

## Step 2: Initialize Database

```bash
python main.py setup
```

## Step 3: Import Your First Conversations

### Option A: Claude Code (Recommended for testing)
If you have Claude Code installed, it typically stores sessions in:
- Linux/Mac: `~/.claude_code`
- Windows: `%APPDATA%/Claude Code`

```bash
python main.py sync claude_code ~/.claude_code
```

### Option B: OpenAI Export
1. Export your data from https://chat.openai.com
2. Extract the ZIP file
3. Run:
```bash
python main.py sync openai /path/to/extracted/folder
```

## Step 4: Start the Application

### Terminal 1: Start Backend
```bash
python main.py server
```

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
```

## Step 5: Explore Your Data

1. Open your browser to `http://localhost:3000`
2. Click "Dashboard" to see statistics
3. Click "Conversations" to browse
4. Click "Search" to try semantic search
5. Try searching for: "how to implement authentication"

## Quick Commands

```bash
# View statistics
python main.py stats

# Sync specific source
python main.py sync claude_code /path/to/data

# Start API server only
python main.py server

# Start auto-sync scheduler
python main.py scheduler
```

## Next Steps

1. **Configure Data Sources**: Edit `.env` file to set your data source paths
2. **Enable Auto-Sync**: Set `AUTO_SYNC_ENABLED=true` in `.env`
3. **Customize Settings**: Adjust truncation, sync intervals, etc. in `.env`
4. **Explore API**: Visit `http://localhost:8000/docs` for API documentation

## Troubleshooting

### "No module named 'src'"
Make sure you're in the project root directory when running commands.

### "Database is locked"
Only one process can access SQLite at a time. Stop other instances.

### Frontend can't connect to backend
Ensure the backend is running on port 8000: `python main.py server`

### Embedding model download is slow
First-time setup downloads ~90MB model. Be patient!

## Example Searches

Try these semantic searches to see the power of Datamine:

- "debugging python errors"
- "react component best practices"
- "database optimization techniques"
- "API authentication methods"
- "git workflow strategies"

## Need Help?

- Check the full README.md for detailed documentation
- Visit the API docs at http://localhost:8000/docs
- Open an issue on GitHub
