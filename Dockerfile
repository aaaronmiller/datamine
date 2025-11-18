FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY src/ ./src/
COPY main.py .
COPY .env.example .env

# Create data directories
RUN mkdir -p /data/db /data/chroma

# Expose API port
EXPOSE 8000

# Run the application
CMD ["python", "main.py", "server"]
