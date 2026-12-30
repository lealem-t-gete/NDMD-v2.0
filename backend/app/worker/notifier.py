import time
import httpx
from app.core.config import settings

_last_sent: dict[int, float] = {}


async def send_offline_alert(device_id: int, device_name: str, ip: str):
    now = time.time()
    if now - _last_sent.get(device_id, 0) < settings.alert_cooldown_seconds:
        return
    _last_sent[device_id] = now

    text = f"[NDMD ALERT] Device OFFLINE: {device_name} ({ip})"

    async with httpx.AsyncClient(timeout=5.0) as client:
        if settings.telegram_bot_token and settings.telegram_chat_id:
            url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
            try:
                await client.post(url, json={"chat_id": settings.telegram_chat_id, "text": text})
            except Exception:
                pass

        if settings.webhook_url:
            try:
                await client.post(settings.webhook_url, json={"content": text, "text": text})
            except Exception:
                pass
