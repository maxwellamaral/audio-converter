#!/bin/bash

# Audio Converter - Quick Start Script
# This script helps you get the application running quickly

set -e

echo "🎵 Audio Converter - Quick Start"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if FFmpeg is available (for local development)
if command -v ffmpeg &> /dev/null; then
    echo "✅ FFmpeg is installed (version: $(ffmpeg -version | head -n1 | cut -d' ' -f3))"
else
    echo "⚠️  FFmpeg is not installed locally (required for local development)"
    echo "   For Docker deployment, FFmpeg is included in the container"
fi

echo ""
echo "Choose deployment mode:"
echo "1) Docker (Recommended - Production ready)"
echo "2) Local Development (Backend + Frontend separately)"
echo ""
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        echo ""
        echo "🐳 Starting with Docker..."
        echo ""
        
        # Build and start containers
        docker-compose up -d --build
        
        echo ""
        echo "✅ Application started successfully!"
        echo ""
        echo "📍 Access the application:"
        echo "   Frontend:  http://localhost"
        echo "   Backend:   http://localhost:8000"
        echo "   API Docs:  http://localhost:8000/docs"
        echo ""
        echo "📊 View logs:"
        echo "   docker-compose logs -f"
        echo ""
        echo "🛑 Stop application:"
        echo "   docker-compose down"
        ;;
        
    2)
        echo ""
        echo "💻 Setting up local development..."
        echo ""
        
        # Check Python
        if ! command -v python3 &> /dev/null; then
            echo "❌ Python 3 is not installed"
            exit 1
        fi
        
        # Check Node.js
        if ! command -v node &> /dev/null; then
            echo "❌ Node.js is not installed"
            exit 1
        fi
        
        # Check uv
        if ! command -v uv &> /dev/null; then
            echo "⚠️  uv is not installed. Installing..."
            pip install uv
        fi
        
        echo "📦 Installing backend dependencies..."
        uv pip install --system fastapi uvicorn python-multipart websockets ffmpeg-python pydantic aiofiles
        
        echo ""
        echo "📦 Installing frontend dependencies..."
        cd src/frontend
        npm install
        cd ../..
        
        echo ""
        echo "✅ Dependencies installed!"
        echo ""
        echo "🚀 To start the application:"
        echo ""
        echo "Terminal 1 (Backend):"
        echo "   uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000"
        echo ""
        echo "Terminal 2 (Frontend):"
        echo "   cd src/frontend && npm run dev"
        echo ""
        echo "📍 Then access:"
        echo "   Frontend:  http://localhost:5173"
        echo "   Backend:   http://localhost:8000"
        echo "   API Docs:  http://localhost:8000/docs"
        ;;
        
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "🎉 Setup complete! Happy converting!"
