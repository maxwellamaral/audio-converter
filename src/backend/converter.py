"""
Audio/Video conversion logic using FFmpeg
"""

import subprocess
import json
import re
import time
from pathlib import Path
from typing import Dict, Optional, AsyncGenerator
import asyncio

SUPPORTED_EXTENSIONS = {'.m4a', '.mp4', '.ogg', '.wav'}


class AudioConverter:
    """Handles audio extraction and conversion from M4A/MP4 to MP3"""
    
    def __init__(self, upload_dir: str = "src/backend/uploads", converted_dir: str = "src/backend/converted"):
        self.upload_dir = Path(upload_dir)
        self.converted_dir = Path(converted_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.converted_dir.mkdir(parents=True, exist_ok=True)
    
    def get_audio_metadata(self, file_path: Path) -> Dict:
        """Extract audio metadata using ffprobe"""
        try:
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(file_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            # Find audio stream
            audio_stream = None
            for stream in data.get("streams", []):
                if stream.get("codec_type") == "audio":
                    audio_stream = stream
                    break
            
            if not audio_stream:
                raise ValueError("No audio stream found in file")
            
            return {
                "channels": int(audio_stream.get("channels", 2)),
                "sample_rate": int(audio_stream.get("sample_rate", 44100)),
                "duration": float(data.get("format", {}).get("duration", 0)),
                "codec": audio_stream.get("codec_name", "unknown")
            }
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to extract metadata: {e.stderr}")
        except json.JSONDecodeError:
            raise Exception("Failed to parse ffprobe output")
    
    async def convert_audio(
        self,
        input_path: Path,
        output_path: Path,
        metadata: Dict
    ) -> AsyncGenerator[Dict, None]:
        """
        Convert M4A to MP3 with progress tracking
        
        Yields progress updates as dictionaries with:
        - progress: percentage (0-100)
        - message: current operation
        - elapsed_time: seconds elapsed
        - estimated_remaining: estimated seconds remaining
        """
        start_time = time.time()
        duration = metadata.get("duration", 0)
        
        # FFmpeg command with original audio parameters
        cmd = [
            "ffmpeg",
            "-i", str(input_path),
            "-vn",  # No video
            "-ar", str(metadata["sample_rate"]),  # Sample rate
            "-ac", str(metadata["channels"]),  # Channels
            "-b:a", "192k",  # Bitrate
            "-y",  # Overwrite output
            "-progress", "pipe:1",  # Progress to stdout
            str(output_path)
        ]
        
        # Start FFmpeg process
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        # Track progress
        last_progress = 0
        pattern = re.compile(r"out_time_ms=(\d+)")
        
        yield {
            "progress": 0,
            "message": "Iniciando conversão...",
            "elapsed_time": 0,
            "estimated_remaining": None
        }
        
        # Read progress from stdout
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            
            line = line.decode("utf-8").strip()
            match = pattern.search(line)
            
            if match and duration > 0:
                # Convert microseconds to seconds
                current_time = int(match.group(1)) / 1_000_000
                progress = min((current_time / duration) * 100, 100)
                
                # Only yield if progress changed significantly
                if progress - last_progress >= 1 or progress >= 100:
                    elapsed = time.time() - start_time
                    
                    # Estimate remaining time
                    if progress > 0:
                        total_estimated = (elapsed / progress) * 100
                        remaining = max(0, total_estimated - elapsed)
                    else:
                        remaining = None
                    
                    yield {
                        "progress": round(progress, 1),
                        "message": f"Convertendo: {round(progress, 1)}%",
                        "elapsed_time": round(elapsed, 1),
                        "estimated_remaining": round(remaining, 1) if remaining else None
                    }
                    
                    last_progress = progress
        
        # Wait for process to complete
        await process.wait()
        
        if process.returncode != 0:
            stderr = await process.stderr.read()
            error_msg = stderr.decode("utf-8")
            raise Exception(f"FFmpeg conversion failed: {error_msg}")
        
        # Final progress update
        elapsed = time.time() - start_time
        yield {
            "progress": 100,
            "message": "Conversão concluída!",
            "elapsed_time": round(elapsed, 1),
            "estimated_remaining": 0
        }
    
    def get_upload_path(self, file_id: str, extension: str = '.m4a') -> Path:
        """Get path for uploaded file with a given extension"""
        ext = extension if extension.startswith('.') else f'.{extension}'
        return self.upload_dir / f"{file_id}{ext}"

    def find_upload_path(self, file_id: str) -> Optional[Path]:
        """Find the uploaded file regardless of its extension"""
        for ext in SUPPORTED_EXTENSIONS:
            path = self.upload_dir / f"{file_id}{ext}"
            if path.exists():
                return path
        return None

    def get_converted_path(self, file_id: str) -> Path:
        """Get path for converted MP3 file"""
        return self.converted_dir / f"{file_id}.mp3"


# Global converter instance
converter = AudioConverter()
