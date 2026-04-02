"""API route handlers for system metrics endpoints.

This module defines all API endpoints for retrieving system information.
Each endpoint returns real-time metrics collected from the system.
"""

import logging

from fastapi import APIRouter, HTTPException

from .schemas import (
    CPUResponse,
    HostResponse,
    MemoryResponse,
    NetworkResponse,
    StorageResponse,
)
from .services import (
    get_cpu_info,
    get_host_info,
    get_memory_info,
    get_network_info,
    get_storage_info,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["System Metrics"])


@router.get(
    "/cpu",
    response_model=CPUResponse,
    summary="Get CPU information",
    description="Returns CPU model, utilization, core count, frequencies, and temperatures.",
)
def cpu_endpoint() -> CPUResponse:
    """Get CPU information and metrics."""
    try:
        return CPUResponse(CPU=get_cpu_info())
    except Exception as e:
        logger.exception("Failed to get CPU info")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve CPU information: {e}")


@router.get(
    "/ram",
    response_model=MemoryResponse,
    summary="Get memory information",
    description="Returns total, available, and cached memory along with swap usage.",
)
def memory_endpoint() -> MemoryResponse:
    """Get memory information and metrics."""
    try:
        return MemoryResponse(Memory=get_memory_info())
    except Exception as e:
        logger.exception("Failed to get memory info")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory information: {e}")


@router.get(
    "/storage",
    response_model=StorageResponse,
    summary="Get storage information",
    description="Returns storage capacity for all mounted partitions.",
)
def storage_endpoint() -> StorageResponse:
    """Get storage information for all mounted partitions."""
    try:
        return StorageResponse(Storages=get_storage_info())
    except Exception as e:
        logger.exception("Failed to get storage info")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve storage information: {e}")


@router.get(
    "/network",
    response_model=NetworkResponse,
    summary="Get network information",
    description="Returns network interface details including IP address, gateway, and transfer statistics.",
)
def network_endpoint() -> NetworkResponse:
    """Get network interface information."""
    try:
        return NetworkResponse(network=get_network_info())
    except Exception as e:
        logger.exception("Failed to get network info")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve network information: {e}")


@router.get(
    "/host",
    response_model=HostResponse,
    summary="Get host information",
    description="Returns host system details including OS, uptime, hostname, and load average.",
)
def host_endpoint() -> HostResponse:
    """Get host system information."""
    try:
        return HostResponse(host=get_host_info())
    except Exception as e:
        logger.exception("Failed to get host info")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve host information: {e}")

