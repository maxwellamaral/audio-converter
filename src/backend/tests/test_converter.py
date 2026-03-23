"""
Tests for audio conversion functionality
"""

import pytest
from pathlib import Path
import asyncio


class TestAudioConverter:
    """Test suite for AudioConverter class"""
    
    def test_converter_initialization(self, converter):
        """Test that converter initializes with correct directories"""
        assert converter.upload_dir.exists()
        assert converter.converted_dir.exists()
    
    def test_get_upload_path(self, converter):
        """Test upload path generation"""
        file_id = "test123"
        path = converter.get_upload_path(file_id)
        assert path.name == f"{file_id}.m4a"
        assert path.parent == converter.upload_dir
    
    def test_get_converted_path(self, converter):
        """Test converted path generation"""
        file_id = "test123"
        path = converter.get_converted_path(file_id)
        assert path.name == f"{file_id}.mp3"
        assert path.parent == converter.converted_dir
    
    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    def test_get_audio_metadata(self, converter, sample_m4a_file):
        """Test metadata extraction from M4A file"""
        metadata = converter.get_audio_metadata(sample_m4a_file)
        
        assert "channels" in metadata
        assert "sample_rate" in metadata
        assert "duration" in metadata
        assert "codec" in metadata
        
        assert metadata["channels"] == 2  # Stereo
        assert metadata["sample_rate"] == 44100
        assert metadata["duration"] > 0
        assert metadata["codec"] == "aac"
    
    @pytest.mark.skipif(
        not Path("/usr/bin/ffmpeg").exists() and not Path("/usr/local/bin/ffmpeg").exists(),
        reason="FFmpeg not installed"
    )
    @pytest.mark.asyncio
    async def test_convert_audio(self, converter, sample_m4a_file, temp_dir):
        """Test audio conversion from M4A to MP3"""
        output_path = temp_dir / "output.mp3"
        metadata = converter.get_audio_metadata(sample_m4a_file)
        
        progress_updates = []
        async for progress in converter.convert_audio(sample_m4a_file, output_path, metadata):
            progress_updates.append(progress)
        
        # Check that we received progress updates
        assert len(progress_updates) > 0
        
        # Check first update
        assert progress_updates[0]["progress"] == 0
        assert "message" in progress_updates[0]
        
        # Check last update
        assert progress_updates[-1]["progress"] == 100
        assert progress_updates[-1]["message"] == "Conversão concluída!"
        
        # Check output file exists
        assert output_path.exists()
        assert output_path.stat().st_size > 0
    
    def test_get_audio_metadata_invalid_file(self, converter, temp_dir):
        """Test metadata extraction with invalid file"""
        invalid_file = temp_dir / "invalid.m4a"
        invalid_file.write_text("not an audio file")
        
        with pytest.raises(Exception):
            converter.get_audio_metadata(invalid_file)
    
    def test_get_audio_metadata_nonexistent_file(self, converter, temp_dir):
        """Test metadata extraction with nonexistent file"""
        nonexistent_file = temp_dir / "nonexistent.m4a"
        
        with pytest.raises(Exception):
            converter.get_audio_metadata(nonexistent_file)
