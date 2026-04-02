"""System metrics collection services.

This module provides functions to collect real-time system information
using psutil. All functions are designed to gracefully handle errors
and return sensible defaults on unsupported platforms.
"""

import logging
import os
import platform
import socket
import subprocess
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

import psutil

# Platform-specific imports
if platform.system() == "Windows":
    import winreg

# Constants
_SYSTEM = platform.system()
_AF_INET = socket.AF_INET  # IPv4 address family

logger = logging.getLogger(__name__)


@dataclass
class CPUSample:
    """A single CPU utilization sample."""

    timestamp: float
    utilisation: float  # 0.0 to 1.0


@dataclass
class CPUHistory:
    """Tracks CPU utilization history for graphing."""

    samples: deque[CPUSample] = field(default_factory=lambda: deque(maxlen=60))

    def record_sample(self, utilisation: float) -> None:
        """Record a CPU utilization sample."""
        self.samples.append(CPUSample(timestamp=time.time(), utilisation=utilisation))

    def get_history(self) -> list[dict[str, Any]]:
        """Get recent samples as list of dicts."""
        return [{"t": s.timestamp, "util": s.utilisation} for s in self.samples]


@dataclass
class NetworkSample:
    """A single network throughput sample."""

    timestamp: float
    rx_bytes: int
    tx_bytes: int


@dataclass
class NetworkHistory:
    """Tracks network throughput history for graphing."""

    samples: deque[NetworkSample] = field(default_factory=lambda: deque(maxlen=60))
    last_rx: int = 0
    last_tx: int = 0
    last_time: float = 0.0

    def record_sample(self) -> tuple[float, float]:
        """Record a new sample and return (rx_speed, tx_speed) in bytes/sec."""
        net_io = psutil.net_io_counters()
        now = time.time()

        rx_speed = 0.0
        tx_speed = 0.0

        if self.last_time > 0:
            elapsed = now - self.last_time
            if elapsed > 0:
                rx_speed = (net_io.bytes_recv - self.last_rx) / elapsed
                tx_speed = (net_io.bytes_sent - self.last_tx) / elapsed

        self.last_rx = net_io.bytes_recv
        self.last_tx = net_io.bytes_sent
        self.last_time = now

        self.samples.append(
            NetworkSample(
                timestamp=now,
                rx_bytes=int(rx_speed),
                tx_bytes=int(tx_speed),
            )
        )

        return rx_speed, tx_speed

    def get_history(self) -> list[dict[str, Any]]:
        """Get recent samples as list of dicts."""
        return [{"t": s.timestamp, "rx": s.rx_bytes, "tx": s.tx_bytes} for s in self.samples]


# Global history trackers
_cpu_history = CPUHistory()
_network_history = NetworkHistory()


def get_cpu_info() -> dict[str, Any]:
    """Get CPU information and metrics.

    Returns:
        Dictionary containing CPU model, utilization, temperatures,
        frequencies, core count, cache information, and history.
    """
    cpu_percent = psutil.cpu_percent(interval=0.1) / 100
    cpu_count = psutil.cpu_count(logical=True)
    cpu_cores = psutil.cpu_count(logical=False)

    # Record CPU sample for history
    _cpu_history.record_sample(cpu_percent)

    frequencies = _get_cpu_frequencies(cpu_count or 1)
    temperatures = _get_cpu_temperatures()
    cpu_model = _get_cpu_model()

    return {
        "model": cpu_model,
        "utilisation": cpu_percent,
        "temperatures": temperatures,
        "frequencies": frequencies,
        "count": cpu_count or 0,
        "cache": None,
        "cores": cpu_cores or 0,
        "history": _cpu_history.get_history(),
    }


def _get_cpu_frequencies(cpu_count: int) -> dict[str, dict[str, float | None]]:
    """Get per-CPU frequency information.

    Args:
        cpu_count: Number of logical CPUs.

    Returns:
        Dictionary mapping CPU names to frequency data.
    """
    frequencies: dict[str, dict[str, float | None]] = {}

    try:
        cpu_freq = psutil.cpu_freq(percpu=True)
        if cpu_freq:
            for i, freq in enumerate(cpu_freq):
                frequencies[f"cpu{i}"] = {
                    "now": freq.current if freq else None,
                    "min": freq.min if freq else None,
                    "base": None,
                    "max": freq.max if freq else None,
                }
        else:
            freq = psutil.cpu_freq(percpu=False)
            for i in range(cpu_count):
                frequencies[f"cpu{i}"] = {
                    "now": freq.current if freq else None,
                    "min": freq.min if freq else None,
                    "base": None,
                    "max": freq.max if freq else None,
                }
    except (OSError, AttributeError) as e:
        logger.debug("Could not get CPU frequencies: %s", e)
        for i in range(cpu_count):
            frequencies[f"cpu{i}"] = {
                "now": None,
                "min": None,
                "base": None,
                "max": None,
            }

    return frequencies


def _get_cpu_temperatures() -> list[float]:
    """Get CPU temperature readings.

    Returns:
        List of temperature values in Celsius.
    """
    temperatures: list[float] = []

    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for entries in temps.values():
                for entry in entries:
                    temperatures.append(entry.current)
    except (AttributeError, OSError) as e:
        logger.debug("Temperature sensors not available: %s", e)

    return temperatures


def _get_cpu_model() -> str:
    """Get the CPU model name.

    Returns:
        Human-readable CPU model string.
    """
    cpu_model = "Unknown Processor"

    try:
        if _SYSTEM == "Windows":
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            )
            cpu_model = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
            winreg.CloseKey(key)
        elif _SYSTEM == "Linux":
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if "model name" in line:
                        cpu_model = line.split(":")[1].strip()
                        break
        elif _SYSTEM == "Darwin":
            result = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode == 0:
                cpu_model = result.stdout.strip()
    except (OSError, FileNotFoundError, KeyError) as e:
        logger.debug("Could not get CPU model: %s", e)

    return cpu_model


def get_memory_info() -> dict[str, Any]:
    """Get memory information and metrics.

    Returns:
        Dictionary containing total, available, cached memory (in KB),
        swap information, and process count.
    """
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    process_count = len(psutil.pids())

    return {
        "total": mem.total // 1024,
        "available": mem.available // 1024,
        "cached": getattr(mem, "cached", 0) // 1024,
        "swap_total": swap.total // 1024,
        "swap_available": (swap.total - swap.used) // 1024,
        "processes": process_count,
    }


def get_storage_info() -> dict[str, dict[str, Any]]:
    """Get storage information for all mounted partitions.

    Returns:
        Dictionary mapping partition names to storage details
        including icon type, total space, and available space.
    """
    storages: dict[str, dict[str, Any]] = {}

    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            name = _get_partition_name(partition)
            icon = _get_partition_icon(partition)

            storages[name] = {
                "icon": icon,
                "total": float(usage.total),
                "available": float(usage.free),
            }
        except (PermissionError, OSError) as e:
            logger.debug("Could not access partition %s: %s", partition.mountpoint, e)
            continue

    return storages


def _get_partition_name(partition: Any) -> str:
    """Get a friendly name for a disk partition.

    Args:
        partition: psutil partition object.

    Returns:
        Human-readable partition name.
    """
    if _SYSTEM == "Windows":
        return partition.device.rstrip("\\")
    elif partition.mountpoint == "/":
        return "Root"
    elif partition.mountpoint.startswith("/tmp"):
        return "Tmp"
    else:
        return partition.mountpoint.split("/")[-1] or partition.mountpoint


def _get_partition_icon(partition: Any) -> str:
    """Determine the icon type for a partition.

    Args:
        partition: psutil partition object.

    Returns:
        Icon identifier string.
    """
    if "removable" in partition.opts.lower():
        return "usb"
    elif partition.fstype == "tmpfs" or "tmp" in partition.mountpoint.lower():
        return "folder"
    return "drive"


def get_network_info() -> dict[str, Any]:
    """Get network interface information.

    Returns:
        Dictionary containing interface name, speed, rx/tx bytes,
        rx/tx speed in bytes/sec, IP address, gateway, and history.
    """
    net_io = psutil.net_io_counters()

    interface_name = "unknown"
    speed: int | None = None
    ip_address: str | None = None
    gateway: str | None = None

    # Record sample and get current speeds
    rx_speed, tx_speed = _network_history.record_sample()

    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for iface_name, iface_addrs in addrs.items():
            if iface_name in stats and stats[iface_name].isup:
                if "loopback" in iface_name.lower() or iface_name.lower() == "lo":
                    continue

                interface_name = iface_name
                speed = stats[iface_name].speed

                for addr in iface_addrs:
                    if addr.family == _AF_INET:
                        ip_address = addr.address
                        break
                break

        gateway = _get_default_gateway()

    except (OSError, KeyError) as e:
        logger.debug("Could not get network info: %s", e)

    return {
        "interface": interface_name,
        "speed": speed,
        "rx": net_io.bytes_recv,
        "tx": net_io.bytes_sent,
        "rx_speed": int(rx_speed),
        "tx_speed": int(tx_speed),
        "ip_address": ip_address,
        "gateway": gateway,
        "history": _network_history.get_history(),
    }


def _get_default_gateway() -> str | None:
    """Get the default gateway IP address.

    Tries multiple methods to find the default gateway,
    starting with netifaces, then falling back to OS-specific commands.

    Returns:
        Gateway IP address string, or None if not found.
    """
    # Try netifaces first (most reliable, cross-platform)
    try:
        import netifaces

        gateways = netifaces.gateways()
        if "default" in gateways and netifaces.AF_INET in gateways["default"]:
            return gateways["default"][netifaces.AF_INET][0]
    except ImportError:
        logger.debug("netifaces not installed, using fallback method")
    except (KeyError, IndexError) as e:
        logger.debug("Could not get gateway via netifaces: %s", e)

    # Fallback to OS-specific methods
    try:
        if _SYSTEM == "Windows":
            result = subprocess.run(
                ["ipconfig"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                check=False,
            )
            for line in result.stdout.split("\n"):
                if "Default Gateway" in line or "Passerelle par défaut" in line:
                    parts = line.split(":")
                    if len(parts) > 1:
                        gateway = parts[1].strip()
                        if gateway:
                            return gateway
        elif _SYSTEM == "Linux":
            result = subprocess.run(
                ["ip", "route", "show", "default"],
                capture_output=True,
                text=True,
                check=False,
            )
            parts = result.stdout.split()
            if len(parts) > 2 and parts[0] == "default" and parts[1] == "via":
                return parts[2]
    except (OSError, FileNotFoundError) as e:
        logger.debug("Could not get gateway via command: %s", e)

    return None


def get_host_info() -> dict[str, Any]:
    """Get host system information.

    Returns:
        Dictionary containing uptime, OS info, hostname,
        application memory usage, and load average.
    """
    boot_time = psutil.boot_time()
    uptime = time.time() - boot_time

    hostname = socket.gethostname()
    os_info = _get_os_info()
    app_memory_kb = psutil.Process().memory_info().rss // 1024
    loadavg = _get_load_average()

    return {
        "uptime": uptime,
        "os": os_info,
        "hostname": hostname,
        "app_memory": app_memory_kb,
        "loadavg": loadavg,
    }


def _get_os_info() -> str:
    """Get human-readable OS information.

    Returns:
        OS name and version string.
    """
    os_info = f"{_SYSTEM} {platform.release()}"

    if _SYSTEM == "Linux":
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        os_info = line.split("=")[1].strip().strip('"')
                        break
        except (OSError, FileNotFoundError) as e:
            logger.debug("Could not read /etc/os-release: %s", e)

    return os_info


def _get_load_average() -> list[float]:
    """Get system load average.

    Returns:
        List of 1, 5, and 15 minute load averages.
        On Windows, returns CPU percentage as approximation.
    """
    try:
        return list(os.getloadavg())
    except (AttributeError, OSError):
        # Load average not available on Windows
        cpu_percent = psutil.cpu_percent(interval=0.1)
        normalized = cpu_percent / 100
        return [normalized, normalized, normalized]
