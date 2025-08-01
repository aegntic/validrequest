from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
import asyncio
from typing import Dict, Set, Optional
from datetime import datetime
import uuid
import logging

from app.api import deps
from app.models.search import Search, SearchStatus
from app.models.result import SearchResult
from app.core.security import verify_token
from app.services.redis_service import redis_service
from app.db.session import AsyncSessionLocal
from app.core.cors import validate_websocket_origin

router = APIRouter()
logger = logging.getLogger(__name__)

# Enhanced Connection manager with room-based subscriptions
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self.user_rooms: Dict[str, Set[str]] = {}  # user_id -> set of room_ids
        self.room_connections: Dict[str, Set[tuple[str, WebSocket]]] = {}  # room_id -> set of (user_id, websocket)
        self.connection_metadata: Dict[WebSocket, dict] = {}  # Store connection metadata
        
    async def connect(self, websocket: WebSocket, user_id: str, metadata: Optional[dict] = None):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
            self.user_rooms[user_id] = set()
        self.active_connections[user_id].add(websocket)
        
        # Store connection metadata
        self.connection_metadata[websocket] = {
            "user_id": user_id,
            "connected_at": datetime.utcnow(),
            "last_ping": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        # Send connection success message
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        }))
        
    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                
        # Remove from all rooms
        if user_id in self.user_rooms:
            for room_id in self.user_rooms[user_id].copy():
                self.leave_room(user_id, room_id, websocket)
            if not self.user_rooms[user_id]:
                del self.user_rooms[user_id]
                
        # Clean up metadata
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
            
    async def join_room(self, user_id: str, room_id: str, websocket: WebSocket):
        """Join a room for receiving targeted updates"""
        if room_id not in self.room_connections:
            self.room_connections[room_id] = set()
        self.room_connections[room_id].add((user_id, websocket))
        self.user_rooms[user_id].add(room_id)
        
        # Send room join confirmation
        await websocket.send_text(json.dumps({
            "type": "room_joined",
            "room_id": room_id,
            "timestamp": datetime.utcnow().isoformat()
        }))
        
    def leave_room(self, user_id: str, room_id: str, websocket: WebSocket):
        """Leave a room"""
        if room_id in self.room_connections:
            self.room_connections[room_id].discard((user_id, websocket))
            if not self.room_connections[room_id]:
                del self.room_connections[room_id]
        if user_id in self.user_rooms:
            self.user_rooms[user_id].discard(room_id)
            
    async def send_to_room(self, room_id: str, data: dict):
        """Send message to all connections in a room"""
        if room_id in self.room_connections:
            message = json.dumps(data)
            disconnected = []
            for user_id, websocket in self.room_connections[room_id]:
                try:
                    await websocket.send_text(message)
                except:
                    disconnected.append((user_id, websocket))
                    
            # Clean up disconnected connections
            for user_id, websocket in disconnected:
                self.disconnect(websocket, user_id)
                
    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.warning(f"Failed to send message to user {user_id}: {e}")
                    disconnected.append(connection)
                    
            # Clean up disconnected connections
            for conn in disconnected:
                self.disconnect(conn, user_id)
                    
    async def broadcast_to_user(self, data: dict, user_id: str):
        message = json.dumps(data)
        await self.send_personal_message(message, user_id)
        
    async def update_ping(self, websocket: WebSocket):
        """Update last ping time for connection"""
        if websocket in self.connection_metadata:
            self.connection_metadata[websocket]["last_ping"] = datetime.utcnow()
            
    async def check_connection_health(self):
        """Check and clean up stale connections"""
        now = datetime.utcnow()
        stale_connections = []
        
        for websocket, metadata in self.connection_metadata.items():
            if (now - metadata["last_ping"]).total_seconds() > 60:  # 60 second timeout
                stale_connections.append((websocket, metadata["user_id"]))
                
        for websocket, user_id in stale_connections:
            logger.info(f"Removing stale connection for user {user_id}")
            self.disconnect(websocket, user_id)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: AsyncSession = Depends(deps.get_db)
):
    """
    Enhanced WebSocket endpoint for real-time search updates with authentication and room-based subscriptions.
    
    Connect with: ws://localhost:8000/api/v1/ws?token=YOUR_JWT_TOKEN
    
    Message Types:
    - subscribe: Subscribe to search updates {"type": "subscribe", "search_id": "xxx"}
    - unsubscribe: Unsubscribe from search {"type": "unsubscribe", "search_id": "xxx"}
    - join_room: Join a room for grouped updates {"type": "join_room", "room_id": "xxx"}
    - leave_room: Leave a room {"type": "leave_room", "room_id": "xxx"}
    - ping: Keep connection alive {"type": "ping"}
    """
    # Validate WebSocket origin
    origin = websocket.headers.get("origin")
    if not validate_websocket_origin(origin):
        logger.warning(f"WebSocket connection rejected - invalid origin: {origin}")
        await websocket.close(code=4003, reason="Origin not allowed")
        return
    
    # Verify token
    try:
        user_id = verify_token(token)
        if not user_id:
            await websocket.close(code=4001, reason="Invalid token")
            return
    except Exception as e:
        logger.error(f"Token verification failed: {e}")
        await websocket.close(code=4001, reason="Invalid token")
        return
        
    # Connect with metadata
    connection_id = str(uuid.uuid4())
    await manager.connect(websocket, user_id, {
        "connection_id": connection_id,
        "user_agent": websocket.headers.get("user-agent", "Unknown")
    })
    
    # Start connection health check
    health_check_task = asyncio.create_task(connection_health_monitor(websocket, user_id))
    
    try:
        while True:
            # Wait for messages from client with timeout
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            except asyncio.TimeoutError:
                # Send ping to check if connection is alive
                await websocket.send_text(json.dumps({"type": "ping"}))
                continue
                
            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "error": "Invalid JSON format"
                }))
                continue
            
            message_type = message.get("type")
            
            if message_type == "subscribe":
                search_id = message.get("search_id")
                if search_id:
                    # Join search-specific room
                    room_id = f"search_{search_id}"
                    await manager.join_room(user_id, room_id, websocket)
                    
                    # Start monitoring this search
                    asyncio.create_task(
                        monitor_search_with_progress(search_id, user_id, room_id, db)
                    )
                else:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "error": "search_id required for subscription"
                    }))
                    
            elif message_type == "unsubscribe":
                search_id = message.get("search_id")
                if search_id:
                    room_id = f"search_{search_id}"
                    manager.leave_room(user_id, room_id, websocket)
                    await websocket.send_text(json.dumps({
                        "type": "unsubscribed",
                        "search_id": search_id
                    }))
                    
            elif message_type == "join_room":
                room_id = message.get("room_id")
                if room_id:
                    await manager.join_room(user_id, room_id, websocket)
                    
            elif message_type == "leave_room":
                room_id = message.get("room_id")
                if room_id:
                    manager.leave_room(user_id, room_id, websocket)
                    await websocket.send_text(json.dumps({
                        "type": "room_left",
                        "room_id": room_id
                    }))
                    
            elif message_type == "ping":
                await manager.update_ping(websocket)
                await websocket.send_text(json.dumps({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                }))
                
            else:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "error": f"Unknown message type: {message_type}"
                }))
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Internal server error"
        }))
    finally:
        health_check_task.cancel()
        manager.disconnect(websocket, user_id)


async def connection_health_monitor(websocket: WebSocket, user_id: str):
    """Monitor connection health and send periodic pings"""
    while True:
        try:
            await asyncio.sleep(30)  # Check every 30 seconds
            await manager.update_ping(websocket)
            await websocket.send_text(json.dumps({
                "type": "ping",
                "timestamp": datetime.utcnow().isoformat()
            }))
        except Exception as e:
            logger.warning(f"Health check failed for user {user_id}: {e}")
            break


async def monitor_search_with_progress(search_id: str, user_id: str, room_id: str, db: AsyncSession):
    """Enhanced search monitoring with progress tracking and structured messages"""
    last_status = None
    last_progress = 0
    retry_count = 0
    max_retries = 300  # 5 minutes at 1 second intervals
    
    # Send search start message
    await manager.send_to_room(room_id, {
        "type": "search_start",
        "search_id": search_id,
        "timestamp": datetime.utcnow().isoformat(),
        "message": "Search initiated"
    })
    
    while retry_count < max_retries:
        try:
            # Get search status
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Search).where(
                        Search.search_id == search_id,
                        Search.user_id == int(user_id)
                    )
                )
                search = result.scalar_one_or_none()
                
                if not search:
                    await manager.send_to_room(room_id, {
                        "type": "error",
                        "search_id": search_id,
                        "error_code": "SEARCH_NOT_FOUND",
                        "message": "Search not found",
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    break
                
                # Calculate progress percentage
                if search.status == SearchStatus.PENDING:
                    progress = 0
                elif search.status == SearchStatus.PROCESSING:
                    # Estimate progress based on time elapsed and sources
                    elapsed = (datetime.utcnow() - search.created_at).total_seconds()
                    estimated_time_per_source = 5  # seconds
                    num_sources = len(search.sources_used or []) or 5
                    estimated_total_time = num_sources * estimated_time_per_source
                    progress = min(int((elapsed / estimated_total_time) * 90), 90)  # Cap at 90%
                elif search.status == SearchStatus.COMPLETED:
                    progress = 100
                else:
                    progress = last_progress
                
                # Send update if status or progress changed significantly
                if search.status != last_status or abs(progress - last_progress) >= 5:
                    last_status = search.status
                    last_progress = progress
                    
                    # Send progress update
                    update = {
                        "type": "progress_update",
                        "search_id": search_id,
                        "status": search.status.value,
                        "progress_percentage": progress,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    
                    # Add stage information
                    if search.status == SearchStatus.PROCESSING:
                        update["stage"] = get_search_stage(progress)
                        update["message"] = get_progress_message(progress)
                    
                    await manager.send_to_room(room_id, update)
                    
                    if search.status == SearchStatus.COMPLETED:
                        # Get results
                        result = await session.execute(
                            select(SearchResult).where(
                                SearchResult.search_id == search.id
                            )
                        )
                        results = result.scalars().all()
                        
                        # Send search complete message
                        await manager.send_to_room(room_id, {
                            "type": "search_complete",
                            "search_id": search_id,
                            "status": "success",
                            "timestamp": datetime.utcnow().isoformat(),
                            "processing_time_ms": search.processing_time_ms,
                            "results_summary": {
                                "total_emails": search.total_emails,
                                "total_profiles": search.total_profiles,
                                "total_hosts": search.total_hosts,
                                "confidence_score": search.confidence_score,
                                "sources_used": search.sources_used
                            },
                            "results_count": len(results)
                        })
                        break
                        
                    elif search.status == SearchStatus.FAILED:
                        await manager.send_to_room(room_id, {
                            "type": "search_complete",
                            "search_id": search_id,
                            "status": "failed",
                            "timestamp": datetime.utcnow().isoformat(),
                            "error_code": "SEARCH_FAILED",
                            "message": "Search processing failed"
                        })
                        break
                        
                # If still processing, wait and check again
                if search.status in [SearchStatus.PENDING, SearchStatus.PROCESSING]:
                    await asyncio.sleep(1)
                    retry_count += 1
                else:
                    break
                    
        except Exception as e:
            logger.error(f"Error monitoring search {search_id}: {e}")
            await manager.send_to_room(room_id, {
                "type": "error",
                "search_id": search_id,
                "error_code": "MONITORING_ERROR",
                "message": "Error monitoring search",
                "timestamp": datetime.utcnow().isoformat()
            })
            break
            
    if retry_count >= max_retries:
        await manager.send_to_room(room_id, {
            "type": "search_complete",
            "search_id": search_id,
            "status": "timeout",
            "error_code": "SEARCH_TIMEOUT",
            "message": "Search monitoring timeout",
            "timestamp": datetime.utcnow().isoformat()
        })


def get_search_stage(progress: int) -> str:
    """Get human-readable search stage based on progress"""
    if progress < 10:
        return "initializing"
    elif progress < 30:
        return "querying_sources"
    elif progress < 60:
        return "aggregating_results"
    elif progress < 90:
        return "validating_data"
    else:
        return "finalizing"


def get_progress_message(progress: int) -> str:
    """Get descriptive message for current progress"""
    if progress < 10:
        return "Initializing search parameters..."
    elif progress < 30:
        return "Querying OSINT sources..."
    elif progress < 60:
        return "Aggregating results from multiple sources..."
    elif progress < 90:
        return "Validating and scoring results..."
    else:
        return "Finalizing search results..."


# Backward compatibility - keep old function
async def monitor_search(search_id: str, user_id: str, db: AsyncSession):
    """Legacy monitor function - redirects to new implementation"""
    room_id = f"search_{search_id}"
    await monitor_search_with_progress(search_id, user_id, room_id, db)