# Audio Converter - Quick Start Script (Windows)
# Run this script with PowerShell

Write-Host "🎵 Audio Converter - Quick Start" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    docker --version | Out-Null
    Write-Host "✅ Docker is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not installed. Please install Docker Desktop first." -ForegroundColor Red
    Write-Host "   Visit: https://docs.docker.com/desktop/install/windows-install/" -ForegroundColor Yellow
    exit 1
}

# Check if Docker Compose is available
try {
    docker-compose --version | Out-Null
    Write-Host "✅ Docker Compose is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker Compose is not installed." -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check if FFmpeg is available (for local development)
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-String "ffmpeg version" | Select-Object -First 1
    Write-Host "✅ FFmpeg is installed ($ffmpegVersion)" -ForegroundColor Green
} catch {
    Write-Host "⚠️  FFmpeg is not installed locally (required for local development)" -ForegroundColor Yellow
    Write-Host "   For Docker deployment, FFmpeg is included in the container" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Choose deployment mode:"
Write-Host "1) Docker (Recommended - Production ready)"
Write-Host "2) Local Development (Backend + Frontend separately)"
Write-Host ""

$choice = Read-Host "Enter choice [1-2]"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🐳 Starting with Docker..." -ForegroundColor Cyan
        Write-Host ""
        
        # Build and start containers
        docker-compose up -d --build
        
        Write-Host ""
        Write-Host "✅ Application started successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "📍 Access the application:" -ForegroundColor Cyan
        Write-Host "   Frontend:  http://localhost"
        Write-Host "   Backend:   http://localhost:8000"
        Write-Host "   API Docs:  http://localhost:8000/docs"
        Write-Host ""
        Write-Host "📊 View logs:" -ForegroundColor Cyan
        Write-Host "   docker-compose logs -f"
        Write-Host ""
        Write-Host "🛑 Stop application:" -ForegroundColor Cyan
        Write-Host "   docker-compose down"
    }
    
    "2" {
        Write-Host ""
        Write-Host "💻 Setting up local development..." -ForegroundColor Cyan
        Write-Host ""
        
        # Check Python
        try {
            python --version | Out-Null
            Write-Host "✅ Python is installed" -ForegroundColor Green
        } catch {
            Write-Host "❌ Python 3 is not installed" -ForegroundColor Red
            exit 1
        }
        
        # Check Node.js
        try {
            node --version | Out-Null
            Write-Host "✅ Node.js is installed" -ForegroundColor Green
        } catch {
            Write-Host "❌ Node.js is not installed" -ForegroundColor Red
            exit 1
        }
        
        # Check uv
        try {
            uv --version | Out-Null
            Write-Host "✅ uv is installed" -ForegroundColor Green
        } catch {
            Write-Host "⚠️  uv is not installed. Installing..." -ForegroundColor Yellow
            pip install uv
        }
        
        Write-Host ""
        Write-Host "📦 Installing backend dependencies..." -ForegroundColor Cyan
        uv pip install --system fastapi uvicorn python-multipart websockets ffmpeg-python pydantic aiofiles
        
        Write-Host ""
        Write-Host "📦 Installing frontend dependencies..." -ForegroundColor Cyan
        Set-Location src\frontend
        npm install
        Set-Location ..\..
        
        Write-Host ""
        Write-Host "✅ Dependencies installed!" -ForegroundColor Green
        Write-Host ""
        Write-Host "🚀 To start the application:" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Terminal 1 (Backend):" -ForegroundColor Yellow
        Write-Host "   uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000"
        Write-Host ""
        Write-Host "Terminal 2 (Frontend):" -ForegroundColor Yellow
        Write-Host "   cd src\frontend"
        Write-Host "   npm run dev"
        Write-Host ""
        Write-Host "📍 Then access:" -ForegroundColor Cyan
        Write-Host "   Frontend:  http://localhost:5173"
        Write-Host "   Backend:   http://localhost:8000"
        Write-Host "   API Docs:  http://localhost:8000/docs"
    }
    
    default {
        Write-Host "Invalid choice" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "🎉 Setup complete! Happy converting!" -ForegroundColor Green
