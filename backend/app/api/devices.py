import asyncio
import ipaddress
from fastapi import APIRouter, Depends, HTTPException, status
from icmplib import async_ping
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import AuditLog, Device, User
from app.schemas.schemas import DeviceCreate, DeviceOut, DeviceUpdate, SubnetScanRequest

router = APIRouter(prefix="/api/devices", tags=["Devices"])


@router.get("", response_model=list[DeviceOut])
async def list_devices(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Device).order_by(Device.id.asc()))
    return result.scalars().all()


@router.get("/summary")
async def summary(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Device))
    devices = result.scalars().all()
    return {
        "total": len(devices),
        "online": sum(1 for d in devices if d.status == "online"),
        "unstable": sum(1 for d in devices if d.status == "unstable"),
        "offline": sum(1 for d in devices if d.status == "offline"),
        "unknown": sum(1 for d in devices if d.status == "unknown"),
    }


@router.post("", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(
    payload: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(["admin", "support"])),
):
    device = Device(
        name=payload.name,
        ip_address=str(payload.ip_address),
        mac_address=payload.mac_address,
        location=payload.location,
        device_type=payload.device_type,
        parent_device_id=payload.parent_device_id,
        protocol=payload.protocol,
        port=payload.port,
    )
    db.add(device)
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="IP address already registered")

    db.add(AuditLog(user_id=user.id, action="CREATE_DEVICE", target_device_id=device.id, details={"ip": str(payload.ip_address)}))
    await db.commit()
    await db.refresh(device)
    return device


@router.put("/{device_id}", response_model=DeviceOut)
async def update_device(
    device_id: int,
    payload: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(["admin", "support"])),
):
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(device, field, str(value) if field == "ip_address" and value is not None else value)

    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate IP address")

    db.add(AuditLog(user_id=user.id, action="UPDATE_DEVICE", target_device_id=device.id))
    await db.commit()
    await db.refresh(device)
    return device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(
    device_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(["admin"])),
):
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    await db.delete(device)
    db.add(AuditLog(user_id=user.id, action="DELETE_DEVICE", target_device_id=device_id))
    await db.commit()


@router.post("/discover")
async def discover_subnet(
    payload: SubnetScanRequest,
    _: User = Depends(require_roles(["admin", "support"])),
):
    try:
        network = ipaddress.ip_network(payload.cidr, strict=False)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid CIDR subnet format")

    hosts = list(network.hosts())[:254]

    async def probe(ip_str: str):
        try:
            res = await async_ping(ip_str, count=1, timeout=0.8, privileged=False)
            if res.is_alive:
                return {"ip_address": ip_str, "latency_ms": round(res.avg_rtt, 2)}
        except Exception:
            return None
        return None

    found = [h for h in await asyncio.gather(*(probe(str(ip)) for ip in hosts)) if h]
    return {"cidr": payload.cidr, "discovered": found}
