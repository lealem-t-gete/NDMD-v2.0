import csv
import io
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User

router = APIRouter(prefix="/api/history", tags=["History & SLA"])


@router.get("/{device_id}")
async def device_history(
    device_id: int,
    hours: int = Query(default=24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    stmt = text(
        """
        SELECT time, status, latency_ms, packet_loss
        FROM device_metrics
        WHERE device_id = :device_id AND time >= NOW() - (:hours || ' hours')::INTERVAL
        ORDER BY time DESC
        LIMIT 500
        """
    )
    rows = (await db.execute(stmt, {"device_id": device_id, "hours": hours})).mappings().all()
    return [dict(r) for r in rows]


@router.get("/sla/report")
async def sla_report(
    hours: int = Query(default=24, ge=1, le=720),
    format: str = Query(default="json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    stmt = text(
        """
        SELECT
            d.id,
            d.name,
            host(d.ip_address) AS ip_address,
            COUNT(m.time) AS total_checks,
            ROUND(
                100.0 * SUM(CASE WHEN m.status = 'online' THEN 1 ELSE 0 END)
                / NULLIF(COUNT(m.time), 0),
                2
            ) AS uptime_pct,
            ROUND(AVG(m.latency_ms)::numeric, 2) AS avg_latency_ms
        FROM devices d
        LEFT JOIN device_metrics m
            ON d.id = m.device_id AND m.time >= NOW() - (:hours || ' hours')::INTERVAL
        GROUP BY d.id, d.name, d.ip_address
        ORDER BY d.id
        """
    )
    rows = [dict(r) for r in (await db.execute(stmt, {"hours": hours})).mappings().all()]

    if format == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=["id", "name", "ip_address", "total_checks", "uptime_pct", "avg_latency_ms"])
        writer.writeheader()
        writer.writerows(rows)
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=ndmd_sla_report.csv"},
        )
    return {"window_hours": hours, "devices": rows}
