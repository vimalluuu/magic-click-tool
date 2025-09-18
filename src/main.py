"""
Main application for Magic Click Tool
FastAPI backend coordinating all modules
"""

import os
import uuid
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger

# Import our modules
from database import db
from camera_a import camera_a
from camera_b import camera_b
from face_processor import face_processor
from photo_quality import quality_assessor


# Pydantic models for API
class SessionRequest(BaseModel):
    session_name: Optional[str] = None

class ThemeRequest(BaseModel):
    theme: str

class SettingsRequest(BaseModel):
    recognition_threshold: Optional[float] = None
    min_quality_score: Optional[float] = None
    capture_frames: Optional[int] = None
    capture_interval: Optional[float] = None
    display_duration: Optional[float] = None

class DisplayRequest(BaseModel):
    photo_id: Optional[str] = None
    test_image: Optional[str] = None


# FastAPI app initialization
app = FastAPI(
    title="Magic Click Tool API",
    description="Automated photo experience system API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
current_session_id = None
connected_displays = set()
connected_controls = set()
system_settings = {
    "recognition_threshold": 0.6,
    "min_quality_score": 0.4,
    "capture_frames": 5,
    "capture_interval": 0.2,
    "display_duration": 5.0
}


# WebSocket connection managers
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except:
            self.disconnect(websocket)

    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                disconnected.append(connection)
        
        # Remove disconnected connections
        for conn in disconnected:
            self.disconnect(conn)


display_manager = ConnectionManager()
control_manager = ConnectionManager()


# Static file serving (adjust path for when running from src directory)
import os
static_path = "../web/static" if os.path.exists("../web/static") else "web/static"
app.mount("/static", StaticFiles(directory=static_path), name="static")


# HTML routes
@app.get("/", response_class=HTMLResponse)
async def root():
    """Redirect to control panel"""
    return """
    <html>
        <head><title>Magic Click Tool</title></head>
        <body>
            <h1>Magic Click Tool</h1>
            <p><a href="/control">Control Panel</a></p>
            <p><a href="/display">Display Interface</a></p>
        </body>
    </html>
    """

@app.get("/control", response_class=HTMLResponse)
async def control_panel():
    """Serve control panel"""
    control_path = "../web/control/index.html" if os.path.exists("../web/control/index.html") else "web/control/index.html"
    return FileResponse(control_path)

@app.get("/display", response_class=HTMLResponse)
async def display_interface():
    """Serve display interface"""
    display_path = "../web/display/index.html" if os.path.exists("../web/display/index.html") else "web/display/index.html"
    return FileResponse(display_path)


# WebSocket endpoints
@app.websocket("/ws/display")
async def websocket_display(websocket: WebSocket):
    await display_manager.connect(websocket)
    connected_displays.add(websocket)
    logger.info("Display client connected")
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        display_manager.disconnect(websocket)
        connected_displays.discard(websocket)
        logger.info("Display client disconnected")

@app.websocket("/ws/control")
async def websocket_control(websocket: WebSocket):
    await control_manager.connect(websocket)
    connected_controls.add(websocket)
    logger.info("Control client connected")
    
    try:
        # Send initial system status
        await send_system_status()
        
        while True:
            # Keep connection alive and handle control messages
            message = await websocket.receive_text()
            logger.debug(f"Received control message: {message}")
    except WebSocketDisconnect:
        control_manager.disconnect(websocket)
        connected_controls.discard(websocket)
        logger.info("Control client disconnected")


# API endpoints
@app.post("/api/session/start")
async def start_session(request: SessionRequest = None):
    """Start a new session"""
    global current_session_id
    
    try:
        # Generate new session ID
        current_session_id = str(uuid.uuid4())
        
        # Create session in database
        success = db.create_session(current_session_id)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to create session in database")
        
        # Start camera systems
        camera_a_started = camera_a.start_capture(current_session_id)
        camera_b_started = camera_b.start_recognition(current_session_id, display_callback=trigger_display)
        
        if not camera_a_started or not camera_b_started:
            logger.warning("Some cameras failed to start")
        
        # Notify control panels
        await send_session_update()
        
        logger.info(f"Session started: {current_session_id}")
        
        return {
            "success": True,
            "session_id": current_session_id,
            "camera_a_status": camera_a_started,
            "camera_b_status": camera_b_started
        }
        
    except Exception as e:
        logger.error(f"Error starting session: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/session/stop")
async def stop_session():
    """Stop current session"""
    global current_session_id
    
    try:
        if current_session_id:
            # Stop camera systems
            camera_a.stop_capture()
            camera_b.stop_recognition()
            
            # End session in database
            db.end_session(current_session_id)
            
            logger.info(f"Session stopped: {current_session_id}")
            current_session_id = None
            
            # Notify control panels
            await send_session_update()
        
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error stopping session: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/session/reset")
async def reset_session():
    """Reset current session"""
    try:
        if current_session_id:
            # Clear session data
            db.clear_session(current_session_id)
            
            # Reset camera statistics
            camera_a.reset_stats()
            camera_b.reset_stats()
            
            logger.info(f"Session reset: {current_session_id}")
            
            # Notify control panels
            await send_stats_update()
        
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error resetting session: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/data/clear")
async def clear_all_data():
    """Clear all data"""
    try:
        # Get all active sessions
        active_sessions = db.get_active_sessions()
        
        # Clear each session
        for session_id in active_sessions:
            db.clear_session(session_id)
        
        # Reset statistics
        camera_a.reset_stats()
        camera_b.reset_stats()
        
        logger.info("All data cleared")
        
        # Notify control panels
        await send_stats_update()
        
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error clearing data: {e}")
        return {"success": False, "error": str(e)}

@app.get("/api/system/status")
async def get_system_status():
    """Get system status"""
    try:
        camera_a_stats = camera_a.get_stats()
        camera_b_stats = camera_b.get_stats()
        
        return {
            "session_id": current_session_id,
            "session_active": current_session_id is not None,
            "camera_a": camera_a_stats,
            "camera_b": camera_b_stats,
            "connected_displays": len(connected_displays),
            "connected_controls": len(connected_controls),
            "settings": system_settings
        }
        
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return {"error": str(e)}

@app.get("/api/photos")
async def get_photos():
    """Get list of captured photos"""
    try:
        if not current_session_id:
            return []
        
        # This would need to be implemented in the database module
        # For now, return empty list
        return []
        
    except Exception as e:
        logger.error(f"Error getting photos: {e}")
        return {"error": str(e)}

@app.get("/api/photo/{photo_id}")
async def get_photo(photo_id: str):
    """Get photo by ID"""
    try:
        # This would need to be implemented to serve actual photo files
        photo_path = f"data/photos/photo_{photo_id}.jpg"
        
        if os.path.exists(photo_path):
            return FileResponse(photo_path)
        else:
            raise HTTPException(status_code=404, detail="Photo not found")
            
    except Exception as e:
        logger.error(f"Error getting photo {photo_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/display/theme")
async def change_display_theme(request: ThemeRequest):
    """Change display theme"""
    try:
        # Broadcast theme change to displays
        await display_manager.broadcast(f'{{"type": "theme_change", "theme": "{request.theme}"}}')
        
        logger.info(f"Display theme changed to: {request.theme}")
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error changing display theme: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/display/test")
async def test_display():
    """Trigger test display"""
    try:
        test_data = {
            "type": "test_display",
            "test_image": "/static/images/test-photo.jpg"
        }
        
        await display_manager.broadcast(f'{{"type": "test_display"}}')
        
        logger.info("Test display triggered")
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error triggering test display: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/display/fallback")
async def show_fallback_display():
    """Show fallback display"""
    try:
        await display_manager.broadcast(f'{{"type": "fallback"}}')
        
        logger.info("Fallback display shown")
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error showing fallback display: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/settings")
async def update_settings(request: SettingsRequest):
    """Update system settings"""
    try:
        global system_settings
        
        # Update settings
        if request.recognition_threshold is not None:
            system_settings["recognition_threshold"] = request.recognition_threshold
            camera_b.update_settings(recognition_threshold=request.recognition_threshold)
        
        if request.min_quality_score is not None:
            system_settings["min_quality_score"] = request.min_quality_score
            camera_a.update_settings(min_quality_score=request.min_quality_score)
        
        if request.capture_frames is not None:
            system_settings["capture_frames"] = request.capture_frames
            camera_a.update_settings(capture_frames=request.capture_frames)
        
        if request.capture_interval is not None:
            system_settings["capture_interval"] = request.capture_interval
            camera_a.update_settings(capture_interval=request.capture_interval)
        
        if request.display_duration is not None:
            system_settings["display_duration"] = request.display_duration
            camera_b.update_settings(display_duration=request.display_duration)
        
        logger.info("System settings updated")
        return {"success": True}
        
    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        return {"success": False, "error": str(e)}


# Helper functions
async def trigger_display(display_data: Dict):
    """Callback function to trigger display"""
    try:
        import json
        message = json.dumps(display_data)
        await display_manager.broadcast(message)
        
        # Update statistics
        await send_stats_update()
        
    except Exception as e:
        logger.error(f"Error triggering display: {e}")

async def send_system_status():
    """Send system status to control panels"""
    try:
        status = await get_system_status()
        import json
        message = json.dumps({"type": "system_status", **status})
        await control_manager.broadcast(message)
        
    except Exception as e:
        logger.error(f"Error sending system status: {e}")

async def send_session_update():
    """Send session update to control panels"""
    try:
        data = {
            "type": "session_update",
            "session_id": current_session_id,
            "session_active": current_session_id is not None
        }
        import json
        message = json.dumps(data)
        await control_manager.broadcast(message)
        
    except Exception as e:
        logger.error(f"Error sending session update: {e}")

async def send_stats_update():
    """Send statistics update to control panels"""
    try:
        camera_a_stats = camera_a.get_stats()
        camera_b_stats = camera_b.get_stats()
        
        stats = {
            "photos_captured": camera_a_stats.get("photos_captured", 0),
            "faces_recognized": camera_b_stats.get("successful_matches", 0),
            "displays_triggered": camera_b_stats.get("displays_triggered", 0)
        }
        
        data = {
            "type": "stats_update",
            "stats": stats
        }
        
        import json
        message = json.dumps(data)
        await control_manager.broadcast(message)
        
    except Exception as e:
        logger.error(f"Error sending stats update: {e}")


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("Magic Click Tool starting up...")
    
    # Ensure data directories exist
    os.makedirs("data/photos", exist_ok=True)
    os.makedirs("data/temp", exist_ok=True)
    
    # Initialize database
    db.init_database()
    
    logger.info("Magic Click Tool startup complete")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Magic Click Tool shutting down...")
    
    # Stop cameras if running
    camera_a.stop_capture()
    camera_b.stop_recognition()
    
    # End current session
    if current_session_id:
        db.end_session(current_session_id)
    
    logger.info("Magic Click Tool shutdown complete")


# Main entry point
if __name__ == "__main__":
    # Configure logging
    logger.add("logs/magic_click.log", rotation="1 day", retention="7 days")
    
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
