"""
Audio Converter Backend - Main Application

FastAPI application for converting M4A audio files to MP3 format
with real-time progress tracking via WebSocket.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from pathlib import Path

from .routes import router
from .websocket_manager import manager

# Create necessary directories
UPLOAD_DIR = Path("src/backend/uploads")
CONVERTED_DIR = Path("src/backend/converted")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CONVERTED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Audio Converter API",
    description="Convert M4A audio files to MP3 with real-time progress tracking",
    version="0.1.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)

@app.on_event("startup")
async def startup_event():
    """Check FFmpeg availability on startup"""
    import subprocess
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("✅ FFmpeg is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  WARNING: FFmpeg not found. Audio conversion will not work.")
        print("   Please install FFmpeg: https://ffmpeg.org/download.html")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Audio Converter API is running",
        "version": "0.1.0"
    }

@app.get("/health")
async def health():
    """Detailed health check"""
    import subprocess
    ffmpeg_available = False
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        ffmpeg_available = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    return {
        "status": "healthy" if ffmpeg_available else "degraded",
        "ffmpeg_available": ffmpeg_available,
        "active_connections": len(manager.active_connections)
    }
