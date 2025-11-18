#!/bin/bash

# Frontend startup script

set -e

cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

echo "Starting frontend development server..."
echo "Frontend will be available at http://localhost:3000"
echo ""

npm run dev
