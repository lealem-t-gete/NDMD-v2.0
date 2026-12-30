from datetime import datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class DeviceCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    ip_address: IPv4Address | IPv6Address
    mac_address: str | None = Field(default=None, max_length=32)
    location: str | None = Field(default=None, max_length=120)
    device_type: str = Field(default="workstation", max_length=50)
    parent_device_id: int | None = None
    protocol: Literal["icmp", "tcp", "http", "snmp"] = "icmp"
    port: int | None = Field(default=None, ge=1, le=65535)


class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    ip_address: IPv4Address | IPv6Address | None = None
    mac_address: str | None = None
    location: str | None = None
    device_type: str | None = None
    parent_device_id: int | None = None
    protocol: Literal["icmp", "tcp", "http", "snmp"] | None = None
    port: int | None = Field(default=None, ge=1, le=65535)


class DeviceOut(BaseModel):
    id: int
    name: str
    ip_address: str
    mac_address: str | None = None
    location: str | None = None
    device_type: str | None = "workstation"
    parent_device_id: int | None = None
    protocol: str
    port: int | None = None
    status: str
    last_latency_ms: float | None = None
    packet_loss: float | None = 0.0
    consecutive_failures: int = 0
    last_checked_at: datetime | None = None

    @field_validator("ip_address", mode="before")
    @classmethod
    def coerce_ip(cls, v):
        return str(v)

    model_config = {"from_attributes": True}


class SubnetScanRequest(BaseModel):
    cidr: str = Field(..., description="e.g. 192.168.1.0/24")


class SettingUpdate(BaseModel):
    poll_interval_seconds: int = Field(..., ge=5, le=3600)
    latency_unstable_ms: float = Field(..., ge=10, le=5000)
    failure_threshold: int = Field(..., ge=1, le=20)
