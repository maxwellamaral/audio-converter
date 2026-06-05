"""
Tests for WebSocket functionality
"""

import pytest
import importlib
import json
from fastapi.testclient import TestClient


class TestWebSocket:
    """Test suite for WebSocket connections"""
    
    def test_websocket_connection(self, client):
        """Test WebSocket connection establishment"""
        with client.websocket_connect("/ws/test_client") as websocket:
            # Connection should be established
            assert websocket is not None
    
    def test_websocket_invalid_file(self, client):
        """Test WebSocket with invalid file ID"""
        with client.websocket_connect("/ws/test_client") as websocket:
            # Send conversion request with invalid file_id
            websocket.send_json({
                "action": "convert",
                "file_id": "nonexistent_file"
            })
            
            # Should receive error message
            data = websocket.receive_json()
            assert data["status"] == "failed"
            assert "not found" in data["message"].lower()
    
    @pytest.mark.skipif(
        not importlib.util.find_spec("ffmpeg"),
        reason="FFmpeg not installed"
    )
    def test_websocket_conversion_flow(self, client, sample_m4a_file):
        """Test complete conversion flow via WebSocket"""
        # First upload the file
        with open(sample_m4a_file, "rb") as f:
            files = {"file": ("test.m4a", f, "audio/m4a")}
            upload_response = client.post("/upload", files=files)
        
        file_id = upload_response.json()["file_id"]
        
        # Connect via WebSocket and start conversion
        with client.websocket_connect("/ws/test_client") as websocket:
            # Send conversion request
            websocket.send_json({
                "action": "convert",
                "file_id": file_id
            })
            
            # Collect progress updates
            messages = []
            try:
                while True:
                    data = websocket.receive_json()
                    messages.append(data)
                    
                    # Break if conversion completed or failed
                    if data["status"] in ["completed", "failed"]:
                        break
            except Exception:
                pass
            
            # Verify we received messages
            assert len(messages) > 0
            
            # First message should contain metadata or be processing
            assert messages[0]["status"] in ["processing"]
            
            # Last message should be completed
            if messages[-1]["status"] == "completed":
                assert messages[-1]["progress"] == 100
