import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as redis
from sqlalchemy import select

from app.api import alerts, auth, devices, history
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.models import User

CHANNEL = "ndmd:device_updates"


class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, message: str):
        for ws in list(self.active):
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(ws)


manager = ConnectionManager()


async def seed_default_admin():
    async with AsyncSessionLocal() as db:
        exists = (await db.execute(select(User).where(User.username == "admin"))).scalar_one_or_none()
        if not exists:
            db.add(User(username="admin", password_hash=hash_password("admin123"), role="admin"))
            await db.commit()


async def redis_listener():
    client = redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = client.pubsub()
    await pubsub.subscribe(CHANNEL)
    try:
        async for msg in pubsub.listen():
            if msg["type"] == "message":
                await manager.broadcast(msg["data"])
    finally:
        await pubsub.unsubscribe(CHANNEL)
        await client.aclose()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await seed_default_admin()
    task = asyncio.create_task(redis_listener())
    yield
    task.cancel()


app = FastAPI(title="NDMD v2.0 API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(history.router)
app.include_router(alerts.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "ndmd-v2"}


@app.websocket("/ws/live")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws)
