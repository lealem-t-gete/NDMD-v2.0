import asyncio
import json
import time
from datetime import datetime, timezone
import asyncpg
import httpx
import redis.asyncio as redis
from icmplib import async_ping

from app.core.config import settings
from app.worker.notifier import send_offline_alert


async def check_tcp(ip: str, port: int, timeout: float = 2.0) -> tuple[bool, float | None]:
    start = time.perf_counter()
    try:
        _, writer = await asyncio.wait_for(asyncio.open_connection(ip, port), timeout=timeout)
        writer.close()
        await writer.wait_closed()
        return True, round((time.perf_counter() - start) * 1000, 2)
    except Exception:
        return False, None


async def check_http(ip: str, port: int | None, timeout: float = 3.0) -> tuple[bool, float | None]:
    url = f"http://{ip}:{port}" if port else f"http://{ip}"
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(url)
            return resp.status_code < 500, round((time.perf_counter() - start) * 1000, 2)
    except Exception:
        return False, None


async def poll_device(device: asyncpg.Record, latency_limit: float, failure_threshold: int) -> dict:
    ip = str(device["ip_address"])
    proto = device["protocol"]
    port = device["port"]
    packet_loss = 0.0

    if proto == "icmp":
        try:
            host = await async_ping(ip, count=3, interval=0.2, timeout=1.5, privileged=True)
            alive = host.is_alive
            latency = round(host.avg_rtt, 2) if alive else None
            packet_loss = host.packet_loss
        except Exception:
            alive, latency, packet_loss = False, None, 1.0
    elif proto == "tcp":
        alive, latency = await check_tcp(ip, port or 22)
    elif proto == "http":
        alive, latency = await check_http(ip, port)
    else:
        alive, latency = False, None

    failures = 0 if alive else device["consecutive_failures"] + 1
    if not alive:
        status = "offline" if failures >= failure_threshold else "unstable"
    elif packet_loss > 0 or (latency is not None and latency > latency_limit):
        status = "unstable"
    else:
        status = "online"

    return {
        "device_id": device["id"],
        "name": device["name"],
        "ip_address": ip,
        "prev_status": device["status"],
        "status": status,
        "latency_ms": latency,
        "packet_loss": packet_loss,
        "consecutive_failures": failures,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


async def run_loop():
    pool = await asyncpg.create_pool(settings.worker_database_url)
    r = redis.from_url(settings.redis_url, decode_responses=True)

    while True:
        interval = settings.poll_interval_seconds
        latency_limit = settings.latency_unstable_ms
        failure_threshold = settings.failure_threshold

        async with pool.acquire() as conn:
            cfg_rows = await conn.fetch("SELECT key, value FROM system_settings")
            cfg = {row["key"]: row["value"] for row in cfg_rows}
            interval = int(cfg.get("poll_interval_seconds", interval))
            latency_limit = float(cfg.get("latency_unstable_ms", latency_limit))
            failure_threshold = int(cfg.get("failure_threshold", failure_threshold))

            devices = await conn.fetch(
                "SELECT id, name, ip_address, protocol, port, status, consecutive_failures FROM devices"
            )
            if devices:
                results = await asyncio.gather(
                    *(poll_device(d, latency_limit, failure_threshold) for d in devices)
                )
                now = datetime.now(timezone.utc)
                for res in results:
                    await conn.execute(
                        """
                        UPDATE devices
                        SET status=$1, last_latency_ms=$2, packet_loss=$3,
                            consecutive_failures=$4, last_checked_at=$5
                        WHERE id=$6
                        """,
                        res["status"],
                        res["latency_ms"],
                        res["packet_loss"],
                        res["consecutive_failures"],
                        now,
                        res["device_id"],
                    )
                    await conn.execute(
                        """
                        INSERT INTO device_metrics (time, device_id, status, latency_ms, packet_loss)
                        VALUES ($1, $2, $3, $4, $5)
                        """,
                        now,
                        res["device_id"],
                        res["status"],
                        res["latency_ms"],
                        res["packet_loss"],
                    )
                    if res["status"] == "offline" and res["prev_status"] != "offline":
                        msg = f"Device {res['name']} ({res['ip_address']}) went OFFLINE."
                        await conn.execute(
                            "INSERT INTO alerts (device_id, severity, message) VALUES ($1, 'critical', $2)",
                            res["device_id"],
                            msg,
                        )
                        await send_offline_alert(res["device_id"], res["name"], res["ip_address"])

                await r.publish("ndmd:device_updates", json.dumps({"type": "batch_update", "devices": results}))

        await asyncio.sleep(max(5, interval))


if __name__ == "__main__":
    asyncio.run(run_loop())
