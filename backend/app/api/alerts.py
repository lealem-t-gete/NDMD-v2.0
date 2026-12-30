from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import Alert, AuditLog, SystemSetting, User
from app.schemas.schemas import SettingUpdate

router = APIRouter(prefix="/api", tags=["Alerts & Settings"])


@router.get("/alerts")
async def list_alerts(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Alert).order_by(Alert.created_at.desc()).limit(100))
    return result.scalars().all()


@router.post("/alerts/{alert_id}/ack")
async def acknowledge_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(["admin", "support"])),
):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.acknowledged = True
    db.add(AuditLog(user_id=user.id, action="ACK_ALERT", target_device_id=alert.device_id))
    await db.commit()
    return {"status": "acknowledged", "alert_id": alert_id}


@router.get("/settings")
async def get_settings(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    rows = (await db.execute(select(SystemSetting))).scalars().all()
    return {r.key: r.value for r in rows}


@router.put("/settings")
async def update_settings(
    payload: SettingUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(["admin"])),
):
    updates = {
        "poll_interval_seconds": str(payload.poll_interval_seconds),
        "latency_unstable_ms": str(payload.latency_unstable_ms),
        "failure_threshold": str(payload.failure_threshold),
    }
    for k, v in updates.items():
        row = await db.get(SystemSetting, k)
        if row:
            row.value = v
        else:
            db.add(SystemSetting(key=k, value=v))
    db.add(AuditLog(user_id=user.id, action="UPDATE_SETTINGS", details=updates))
    await db.commit()
    return updates
