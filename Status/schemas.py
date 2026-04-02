"""Pydantic schemas for API request and response models.

This module defines all data models used by the API endpoints,
providing automatic validation and OpenAPI documentation.
"""

from pydantic import BaseModel, Field


class CPUFrequency(BaseModel):
    """CPU frequency information for a single core."""

    now: float | None = Field(None, description="Current frequency in MHz")
    min: float | None = Field(None, description="Minimum frequency in MHz")
    base: float | None = Field(None, description="Base frequency in MHz")
    max: float | None = Field(None, description="Maximum frequency in MHz")


class CPUSample(BaseModel):
    """A single CPU utilization sample for graphing."""

    t: float = Field(..., description="Timestamp of the sample")
    util: float = Field(..., ge=0, le=1, description="CPU utilization (0-1) at this sample")


class CPUInfo(BaseModel):
    """Detailed CPU information and metrics."""

    model: str = Field(
        ..., description="CPU model name", examples=["AMD Ryzen 7 5800H with Radeon Graphics"]
    )
    utilisation: float = Field(
        ..., ge=0, le=1, description="CPU utilization as decimal (0-1)", examples=[0.25]
    )
    temperatures: list[float] = Field(
        default_factory=list, description="Temperature readings in Celsius"
    )
    frequencies: dict[str, CPUFrequency] = Field(..., description="Per-core frequency information")
    count: int = Field(..., ge=0, description="Number of logical CPUs", examples=[16])
    cache: int | None = Field(None, description="CPU cache size in KB")
    cores: int = Field(..., ge=0, description="Number of physical cores", examples=[8])
    history: list[CPUSample] = Field(default_factory=list, description="Recent utilization samples")


class CPUResponse(BaseModel):
    """Response model for CPU endpoint."""

    CPU: CPUInfo = Field(..., description="CPU information and metrics")


class MemoryInfo(BaseModel):
    """System memory information."""

    total: int = Field(..., ge=0, description="Total memory in KB", examples=[16777216])
    available: int = Field(..., ge=0, description="Available memory in KB", examples=[8388608])
    cached: int = Field(..., ge=0, description="Cached memory in KB", examples=[4194304])
    swap_total: int = Field(..., ge=0, description="Total swap space in KB")
    swap_available: int = Field(..., ge=0, description="Available swap space in KB")
    processes: int = Field(..., ge=0, description="Number of running processes", examples=[256])


class MemoryResponse(BaseModel):
    """Response model for memory endpoint."""

    Memory: MemoryInfo = Field(..., description="Memory information and metrics")


class StorageDevice(BaseModel):
    """Storage device information."""

    icon: str = Field(
        ..., description="Icon identifier for the device type", examples=["drive", "usb", "folder"]
    )
    total: float = Field(..., ge=0, description="Total storage space in bytes")
    available: float = Field(..., ge=0, description="Available storage space in bytes")


class StorageResponse(BaseModel):
    """Response model for storage endpoint."""

    Storages: dict[str, StorageDevice] = Field(
        ..., description="Map of partition names to storage info"
    )


class NetworkSample(BaseModel):
    """A single network throughput sample for graphing."""

    t: float = Field(..., description="Timestamp of the sample")
    rx: int = Field(..., ge=0, description="RX speed in bytes/sec at this sample")
    tx: int = Field(..., ge=0, description="TX speed in bytes/sec at this sample")


class NetworkInfo(BaseModel):
    """Network interface information."""

    interface: str = Field(..., description="Network interface name", examples=["Wi-Fi", "eth0"])
    speed: int | None = Field(None, description="Interface speed in Mbps", examples=[1000])
    rx: int = Field(..., ge=0, description="Total bytes received")
    tx: int = Field(..., ge=0, description="Total bytes transmitted")
    rx_speed: int = Field(..., ge=0, description="Current RX speed in bytes/sec")
    tx_speed: int = Field(..., ge=0, description="Current TX speed in bytes/sec")
    ip_address: str | None = Field(None, description="IPv4 address", examples=["192.168.1.100"])
    gateway: str | None = Field(None, description="Default gateway IP", examples=["192.168.1.1"])
    history: list[NetworkSample] = Field(
        default_factory=list, description="Recent throughput samples"
    )


class NetworkResponse(BaseModel):
    """Response model for network endpoint."""

    network: NetworkInfo = Field(..., description="Network interface information")


class HostInfo(BaseModel):
    """Host system information."""

    uptime: float = Field(..., ge=0, description="System uptime in seconds", examples=[86400.5])
    os: str = Field(..., description="Operating system name and version", examples=["Windows 11"])
    hostname: str = Field(..., description="System hostname", examples=["my-computer"])
    app_memory: int = Field(
        ..., ge=0, description="Application memory usage in KB", examples=[32768]
    )
    loadavg: list[float] = Field(
        ..., min_length=3, max_length=3, description="1, 5, 15 minute load averages"
    )


class HostResponse(BaseModel):
    """Response model for host endpoint."""

    host: HostInfo = Field(..., description="Host system information")
