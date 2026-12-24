
import platform
import psutil
from datetime import datetime


def get_system_info():
    """Collect current system information."""

    # CPU information
    cpu_usage = psutil.cpu_percent(interval=1)
    cpu_count = psutil.cpu_count(logical=True)
    physical_cores = psutil.cpu_count(logical=False)

    cpu_frequency = psutil.cpu_freq()
    frequency = (
        round(cpu_frequency.current, 2)
        if cpu_frequency
        else 0
    )

    # RAM information
    memory = psutil.virtual_memory()

    # Disk information
    disk = psutil.disk_usage("/")

    # System information
    return {
        "OS": platform.system(),
        "OS Version": platform.release(),
        "Platform": platform.platform(),
        "Processor": platform.processor() or "Not available",
        "CPU Usage": cpu_usage,
        "Logical Cores": cpu_count,
        "Physical Cores": physical_cores,
        "CPU Frequency": frequency,
        "Total RAM": round(memory.total / (1024 ** 3), 2),
        "Used RAM": round(memory.used / (1024 ** 3), 2),
        "Available RAM": round(memory.available / (1024 ** 3), 2),
        "RAM Usage": memory.percent,
        "Total Disk": round(disk.total / (1024 ** 3), 2),
        "Used Disk": round(disk.used / (1024 ** 3), 2),
        "Free Disk": round(disk.free / (1024 ** 3), 2),
        "Disk Usage": disk.percent,
        "Last Updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
