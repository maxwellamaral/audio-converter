"""
WebSocket connection manager for real-time progress updates
"""

from fastapi import WebSocket
from typing import Dict, List
import json
import asyncio


class ConnectionManager:
    """Manages WebSocket connections and broadcasts messages"""
    
    def __init__(self):
        # Map of client_id to WebSocket connection
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, client_id: str, websocket: WebSocket):
        """Accept and store a new WebSocket connection"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        print(f"✅ Client {client_id} connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, client_id: str):
        """Remove a WebSocket connection"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            print(f"❌ Client {client_id} disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, client_id: str):
        """Send a message to a specific client"""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_text(json.dumps(message))
            except Exception as e:
                print(f"Error sending message to {client_id}: {e}")
                self.disconnect(client_id)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients"""
        disconnected_clients = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                print(f"Error broadcasting to {client_id}: {e}")
                disconnected_clients.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected_clients:
            self.disconnect(client_id)
    
    async def send_progress_update(
        self,
        client_id: str,
        file_id: str,
        status: str,
        progress: float,
        message: str,
        elapsed_time: float,
        estimated_remaining: float = None,
        metadata: dict = None
    ):
        """Send a progress update to a specific client"""
        update = {
            "file_id": file_id,
            "status": status,
            "progress": progress,
            "message": message,
            "elapsed_time": elapsed_time,
            "estimated_remaining": estimated_remaining,
            "metadata": metadata
        }
        await self.send_personal_message(update, client_id)


# Global connection manager instance
manager = ConnectionManager()
