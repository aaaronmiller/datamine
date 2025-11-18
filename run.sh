#!/bin/bash

# Datamine startup script

set -e

echo "Starting Datamine..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "Installing Python dependencies..."
pip install -q -r requirements.txt

# Download spaCy model if not present
python -c "import spacy; spacy.load('en_core_web_sm')" 2>/dev/null || {
    echo "Downloading spaCy model..."
    python -m spacy download en_core_web_sm
}

# Initialize database if it doesn't exist
if [ ! -f "datamine.db" ]; then
    echo "Initializing database..."
    python main.py setup
fi

# Start the application
echo ""
echo "Starting backend server..."
echo "API will be available at http://localhost:8000"
echo "API docs at http://localhost:8000/docs"
echo ""

python main.py server
