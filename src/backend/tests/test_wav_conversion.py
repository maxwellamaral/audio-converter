"""
Tests for WAV to MP3 conversion functionality
"""

import pytest
from pathlib import Path
import importlib
import asyncio


class TestWavConversion:
    """Test suite for WAV conversion functionality"""

    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    def test_get_audio_metadata_wav(self, converter, sample_wav_file):
        """Test metadata extraction from WAV file"""
        metadata = converter.get_audio_metadata(sample_wav_file)
        
        assert "channels" in metadata
        assert "sample_rate" in metadata
        assert "duration" in metadata
        assert "codec" in metadata
        
        assert metadata["channels"] == 2  # Stereo
        assert metadata["sample_rate"] == 44100
        assert metadata["duration"] > 0
        assert metadata["codec"] == "pcm_s16le"

    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    @pytest.mark.asyncio
    async def test_convert_wav_to_mp3(self, converter, sample_wav_file, temp_dir):
        """Test audio conversion from WAV to MP3"""
        output_path = temp_dir / "output.mp3"
        metadata = converter.get_audio_metadata(sample_wav_file)
        
        progress_updates = []
        async for progress in converter.convert_audio(sample_wav_file, output_path, metadata):
            progress_updates.append(progress)
        
        # Check that we received progress updates
        assert len(progress_updates) > 0
        
        # Check first update
        assert progress_updates[0]["progress"] == 0
        
        # Check last update
        assert progress_updates[-1]["progress"] == 100
        assert progress_updates[-1]["message"] == "Conversão concluída!"
        
        # Check output file exists
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_upload_valid_wav_file(self, client, sample_wav_file):
        """Test uploading a valid WAV file"""
        with open(sample_wav_file, "rb") as f:
            files = {"file": ("test.wav", f, "audio/wav")}
            response = client.post("/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert data["filename"] == "test.wav"
        assert data["size"] > 0
        assert "message" in data

    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    def test_full_wav_upload_convert_download_flow(self, client, sample_wav_file):
        """Test complete flow: upload WAV -> convert -> download MP3"""
        # 1. Upload WAV file
        with open(sample_wav_file, "rb") as f:
            files = {"file": ("test.wav", f, "audio/wav")}
            upload_response = client.post("/upload", files=files)
        
        assert upload_response.status_code == 200
        file_id = upload_response.json()["file_id"]
        
        # 2. Start conversion (returns immediately, actual conversion via WebSocket)
        convert_response = client.post(f"/convert/{file_id}")
        assert convert_response.status_code == 200
        assert convert_response.json()["status"] == "pending"

        # 3. Connect via WebSocket and perform the actual conversion
        with client.websocket_connect("/ws/test_client") as websocket:
            websocket.send_json({
                "action": "convert",
                "file_id": file_id
            })
            
            messages = []
            try:
                while True:
                    data = websocket.receive_json()
                    messages.append(data)
                    if data["status"] in ["completed", "failed"]:
                        break
            except Exception:
                pass
            
            assert len(messages) > 0
            assert messages[-1]["status"] == "completed"

        # 4. Download converted MP3
        download_response = client.get(f"/download/{file_id}")
        assert download_response.status_code == 200
        assert download_response.headers["content-type"] == "audio/mpeg"
        assert len(download_response.content) > 0
