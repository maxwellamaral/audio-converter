"""
API routes for audio conversion
"""

from fastapi import APIRouter, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
import uuid
import aiofiles
from pathlib import Path
import os

from .models import (
    UploadResponse,
    ConversionRequest,
    ConversionResponse,
    ConversionStatus,
    ErrorResponse
)
from .converter import converter
from .websocket_manager import manager

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload an M4A or MP4 file

    Returns a unique file_id for tracking the conversion
    """
    filename_lower = file.filename.lower()
    if filename_lower.endswith('.m4a'):
        extension = '.m4a'
    elif filename_lower.endswith('.mp4'):
        extension = '.mp4'
    elif filename_lower.endswith('.ogg'):
        extension = '.ogg'
    elif filename_lower.endswith('.wav'):
        extension = '.wav'
    else:
        raise HTTPException(
            status_code=400,
            detail="Only M4A, MP4, OGG and WAV files are supported"
        )

    # Generate unique file ID
    file_id = str(uuid.uuid4())
    file_path = converter.get_upload_path(file_id, extension)
    
    # Save uploaded file
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        file_size = len(content)
        
        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            size=file_size,
            message="File uploaded successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )


@router.post("/convert/{file_id}", response_model=ConversionResponse)
async def start_conversion(file_id: str):
    """
    Start conversion for an uploaded M4A or MP4 file

    The actual conversion happens asynchronously and progress
    is sent via WebSocket
    """
    input_path = converter.find_upload_path(file_id)

    if not input_path or not input_path.exists():
        raise HTTPException(
            status_code=404,
            detail="File not found. Please upload the file first."
        )
    
    return ConversionResponse(
        file_id=file_id,
        status=ConversionStatus.PENDING,
        message="Conversion request received. Connect via WebSocket for progress updates."
    )


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for real-time conversion progress
    
    Expects messages in format: {"action": "convert", "file_id": "..."}
    """
    await manager.connect(client_id, websocket)
    
    try:
        while True:
            # Receive conversion request
            data = await websocket.receive_json()
            action = data.get("action")
            file_id = data.get("file_id")
            
            if action == "convert" and file_id:
                input_path = converter.find_upload_path(file_id)
                output_path = converter.get_converted_path(file_id)

                if not input_path or not input_path.exists():
                    await manager.send_personal_message(
                        {
                            "file_id": file_id,
                            "status": "failed",
                            "progress": 0,
                            "message": "File not found",
                            "elapsed_time": 0,
                            "estimated_remaining": None
                        },
                        client_id
                    )
                    continue
                
                try:
                    # Extract metadata
                    metadata = converter.get_audio_metadata(input_path)
                    
                    # Send metadata
                    await manager.send_progress_update(
                        client_id=client_id,
                        file_id=file_id,
                        status="processing",
                        progress=0,
                        message=f"Detectado: {metadata['channels']} canais, {metadata['sample_rate']} Hz",
                        elapsed_time=0,
                        metadata=metadata
                    )
                    
                    # Perform conversion with progress updates
                    async for progress_data in converter.convert_audio(input_path, output_path, metadata):
                        await manager.send_progress_update(
                            client_id=client_id,
                            file_id=file_id,
                            status="processing",
                            progress=progress_data["progress"],
                            message=progress_data["message"],
                            elapsed_time=progress_data["elapsed_time"],
                            estimated_remaining=progress_data["estimated_remaining"]
                        )
                    
                    # Send completion message
                    await manager.send_progress_update(
                        client_id=client_id,
                        file_id=file_id,
                        status="completed",
                        progress=100,
                        message="Conversão concluída! Pronto para download.",
                        elapsed_time=progress_data["elapsed_time"],
                        estimated_remaining=0
                    )
                    
                except Exception as e:
                    await manager.send_progress_update(
                        client_id=client_id,
                        file_id=file_id,
                        status="failed",
                        progress=0,
                        message=f"Erro na conversão: {str(e)}",
                        elapsed_time=0,
                        estimated_remaining=None
                    )
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(client_id)


@router.get("/download/{file_id}")
async def download_file(file_id: str):
    """
    Download the converted MP3 file
    """
    file_path = converter.get_converted_path(file_id)
    
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Converted file not found. Please convert the file first."
        )
    
    return FileResponse(
        path=file_path,
        media_type="audio/mpeg",
        filename=f"converted_{file_id}.mp3"
    )


@router.delete("/cleanup/{file_id}")
async def cleanup_files(file_id: str):
    """
    Delete uploaded and converted files for a given file_id
    """
    output_path = converter.get_converted_path(file_id)

    deleted = []

    input_path = converter.find_upload_path(file_id)
    if input_path and input_path.exists():
        os.remove(input_path)
        deleted.append("upload")
    
    if output_path.exists():
        os.remove(output_path)
        deleted.append("converted")
    
    return {
        "file_id": file_id,
        "deleted": deleted,
        "message": f"Cleaned up {len(deleted)} file(s)"
    }
