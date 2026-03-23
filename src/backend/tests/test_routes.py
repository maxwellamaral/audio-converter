"""
Tests for API routes
"""

import pytest
from pathlib import Path
import io


class TestAPIRoutes:
    """Test suite for API endpoints"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns OK"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "ffmpeg_available" in data
        assert "active_connections" in data
    
    def test_upload_valid_file(self, client, sample_m4a_file):
        """Test uploading a valid M4A file"""
        with open(sample_m4a_file, "rb") as f:
            files = {"file": ("test.m4a", f, "audio/m4a")}
            response = client.post("/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert data["filename"] == "test.m4a"
        assert data["size"] > 0
        assert "message" in data
    
    def test_upload_invalid_extension(self, client, temp_dir):
        """Test uploading file with invalid extension"""
        invalid_file = temp_dir / "test.txt"
        invalid_file.write_text("not an audio file")
        
        with open(invalid_file, "rb") as f:
            files = {"file": ("test.txt", f, "text/plain")}
            response = client.post("/upload", files=files)
        
        assert response.status_code == 400
        assert "M4A" in response.json()["detail"]
    
    def test_convert_nonexistent_file(self, client):
        """Test conversion with nonexistent file ID"""
        response = client.post("/convert/nonexistent_id")
        assert response.status_code == 404
    
    def test_download_nonexistent_file(self, client):
        """Test download with nonexistent file ID"""
        response = client.get("/download/nonexistent_id")
        assert response.status_code == 404
    
    def test_cleanup_files(self, client):
        """Test cleanup endpoint"""
        response = client.delete("/cleanup/test_id")
        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert "deleted" in data
        assert "message" in data
    
    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    def test_full_upload_convert_download_flow(self, client, sample_m4a_file):
        """Test complete flow: upload -> convert -> download"""
        # 1. Upload file
        with open(sample_m4a_file, "rb") as f:
            files = {"file": ("test.m4a", f, "audio/m4a")}
            upload_response = client.post("/upload", files=files)
        
        assert upload_response.status_code == 200
        file_id = upload_response.json()["file_id"]
        
        # 2. Start conversion (returns immediately, actual conversion via WebSocket)
        convert_response = client.post(f"/convert/{file_id}")
        assert convert_response.status_code == 200
        assert convert_response.json()["status"] == "pending"
        
        # Note: Full conversion testing requires WebSocket connection
        # which is tested separately in test_websocket.py
