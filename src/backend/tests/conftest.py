"""
Pytest configuration and fixtures
"""

import pytest
import asyncio
from pathlib import Path
from fastapi.testclient import TestClient
import tempfile
import shutil

from src.backend.main import app
from src.backend.converter import AudioConverter


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def converter(temp_dir):
    """Create an AudioConverter instance with temporary directories"""
    upload_dir = temp_dir / "uploads"
    converted_dir = temp_dir / "converted"
    upload_dir.mkdir(exist_ok=True)
    converted_dir.mkdir(exist_ok=True)
    
    return AudioConverter(
        upload_dir=str(upload_dir),
        converted_dir=str(converted_dir)
    )


@pytest.fixture
def sample_m4a_file(temp_dir):
    """
    Create a minimal M4A file for testing
    Note: This creates a very small test file using FFmpeg
    """
    import subprocess
    
    output_file = temp_dir / "test_audio.m4a"
    
    try:
        # Generate a 1-second silent audio file
        subprocess.run([
            "ffmpeg",
            "-f", "lavfi",
            "-i", "anullsrc=r=44100:cl=stereo",
            "-t", "1",
            "-c:a", "aac",
            "-b:a", "128k",
            "-y",
            str(output_file)
        ], check=True, capture_output=True)
        
        return output_file
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("FFmpeg not available for test file generation")


@pytest.fixture
def sample_wav_file(temp_dir):
    """
    Create a minimal WAV file for testing
    Note: This creates a very small test file using FFmpeg
    """
    import subprocess
    
    output_file = temp_dir / "test_audio.wav"
    
    try:
        # Generate a 1-second silent audio file
        subprocess.run([
            "ffmpeg",
            "-f", "lavfi",
            "-i", "anullsrc=r=44100:cl=stereo",
            "-t", "1",
            "-c:a", "pcm_s16le",
            "-y",
            str(output_file)
        ], check=True, capture_output=True)
        
        return output_file
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("FFmpeg not available for test file generation")
