"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class ConversionStatus(str, Enum):
    """Conversion status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class AudioMetadata(BaseModel):
    """Audio file metadata"""
    channels: int = Field(..., description="Number of audio channels")
    sample_rate: int = Field(..., description="Sample rate in Hz")
    duration: float = Field(..., description="Duration in seconds")
    codec: str = Field(..., description="Audio codec")


class UploadResponse(BaseModel):
    """Response after file upload"""
    file_id: str = Field(..., description="Unique file identifier")
    filename: str = Field(..., description="Original filename")
    size: int = Field(..., description="File size in bytes")
    message: str = Field(..., description="Status message")


class ConversionRequest(BaseModel):
    """Request to start conversion"""
    file_id: str = Field(..., description="File identifier from upload")


class ConversionResponse(BaseModel):
    """Response after starting conversion"""
    file_id: str = Field(..., description="File identifier")
    status: ConversionStatus = Field(..., description="Current conversion status")
    message: str = Field(..., description="Status message")


class ProgressUpdate(BaseModel):
    """WebSocket progress update message"""
    file_id: str = Field(..., description="File identifier")
    status: ConversionStatus = Field(..., description="Current status")
    progress: float = Field(..., ge=0, le=100, description="Progress percentage (0-100)")
    message: str = Field(..., description="Current operation message")
    elapsed_time: float = Field(..., description="Elapsed time in seconds")
    estimated_remaining: Optional[float] = Field(None, description="Estimated remaining time in seconds")
    metadata: Optional[AudioMetadata] = Field(None, description="Audio metadata")


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
