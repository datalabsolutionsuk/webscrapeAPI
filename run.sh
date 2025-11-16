#!/bin/bash
# Startup script for Web Scraping API

echo "🚀 Starting Web Scraping API..."

# Check if .env exists, if not copy from example
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update the .env file with your configuration!"
fi

# Create necessary directories
mkdir -p backend/exports
mkdir -p backend/data

# Check if running with Docker
if command -v docker-compose &> /dev/null; then
    echo "🐳 Starting with Docker Compose..."
    docker-compose up -d
    echo ""
    echo "✅ API is starting up!"
    echo "📚 Documentation: http://localhost:8000/docs"
    echo "🎨 Dashboard: http://localhost:8000"
    echo ""
    echo "To view logs: docker-compose logs -f api"
    echo "To stop: docker-compose down"
else
    echo "📦 Installing Python dependencies..."
    cd backend
    pip install -r requirements.txt

    echo "🚀 Starting API server..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
fi
