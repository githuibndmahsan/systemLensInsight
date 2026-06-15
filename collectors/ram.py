import platform
import subprocess
import psutil


def run_cmd(command):
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def bytes_to_gb(value):
    try:
        return round(value / (1024 ** 3), 2)
    except Exception:
        return "Not Available"


def get_ram_info():
    os_name = platform.system()
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()

    data = {
        "total_ram_gb": bytes_to_gb(vm.total),
        "available_ram_gb": bytes_to_gb(vm.available),
        "used_ram_gb": bytes_to_gb(vm.used),
        "ram_usage_percent": vm.percent,
        "swap_total_gb": bytes_to_gb(swap.total),
        "swap_used_gb": bytes_to_gb(swap.used),
        "swap_usage_percent": swap.percent,
        "source": "psutil + OS commands",
        "confidence": "High for capacity/usage, Medium for module-level details",
        "limitation": "RAM speed/type/slot details may be unavailable on some systems without privileged tools."
    }

    if os_name == "Darwin":
        data["memory_from_system_profiler"] = run_cmd(
            "system_profiler SPMemoryDataType"
        )
        data["memory_pressure"] = run_cmd(
            "memory_pressure | head -20"
        )
        data["vm_stat"] = run_cmd(
            "vm_stat | head -20"
        )

    elif os_name == "Linux":
        data["memory_from_free"] = run_cmd("free -h")
        data["memory_modules"] = run_cmd("sudo dmidecode -t memory 2>/dev/null || echo 'Not Available - requires sudo/root permission'")
        data["meminfo_summary"] = run_cmd("cat /proc/meminfo | head -20")

    elif os_name == "Windows":
        data["memory_chips"] = run_cmd(
            "wmic memorychip get Capacity,Speed,Manufacturer,PartNumber,SerialNumber,MemoryType"
        )
        data["physical_memory"] = run_cmd(
            "wmic computersystem get TotalPhysicalMemory"
        )

    return data
