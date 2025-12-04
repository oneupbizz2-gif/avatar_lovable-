import os
import time
import json
import asyncio
from typing import List
from fastapi import FastAPI, WebSocket, Request, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .livekit_utils import create_livekit_token_for_room, create_room_via_rest
from .crawler import extract_links_from_sitemap_or_crawl

app = FastAPI()

# Serve widget static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/widget_static", StaticFiles(directory=static_dir), name="widget_static")

# Simple in-memory map of websocket clients for control messages
CONTROL_CLIENTS = {}

class LinksResponse(BaseModel):
    links: List[str]

@app.get("/api/token")
async def api_token(room: str = None, identity: str = "visitor"):
    """Return a short-lived LiveKit token for the *visitor* to join a pre-
    warmed room.
    The worker should have created the room name ahead of time using the same 
    room id.
    """
    LK_API_KEY = os.getenv("LIVEKIT_API_KEY")
    LK_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
    if not LK_API_KEY or not LK_API_SECRET:
        raise HTTPException(status_code=500, detail="LiveKit keys not configured")
    
    # choose or fallback to default prewarm room
    if not room:
        room = "ai-avatar-prewarm"
        
    token = create_livekit_token_for_room(
        api_key=LK_API_KEY,
        api_secret=LK_API_SECRET, 
        room=room, 
        identity=identity
    )
    return JSONResponse({"token": token, "room": room})

@app.post("/api/links", response_model=LinksResponse)
async def api_links(payload: dict):
    # payload may include "site" or sitemap url
    site = payload.get("site")
    if not site:
        raise HTTPException(status_code=400, detail="site missing")
    links = await extract_links_from_sitemap_or_crawl(site)
    return {"links": links}

@app.get("/widget")
async def widget_index():
    """Return the embed widget HTML for quick testing (same as widget/index.html)"""
    path = os.path.join(static_dir, "index.html")
    return FileResponse(path)

@app.websocket("/ws/control/{session_id}")
async def websocket_control(websocket: WebSocket, session_id: str):
    await websocket.accept()
    CONTROL_CLIENTS[session_id] = websocket
    try:
        while True:
            data = await websocket.receive_text()
            # Forwards: expect JSON commands from frontend -> worker or just broadcast
            obj = json.loads(data)
            # For demonstration, echo back
            await websocket.send_text(json.dumps({"echo": obj}))
    except Exception:
        pass
    finally:
        CONTROL_CLIENTS.pop(session_id, None)

# Serve a minimal healthcheck
@app.get("/health")
async def health():
    return {"ok": True, "ts": time.time()}