import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_gpu_info():
    os_name = platform.system()

    data = {
        "gpu_detected": "Unknown",
        "source": "OS graphics commands",
        "confidence": "Medium",
        "limitation": "Dedicated/integrated GPU details depend on OS and hardware permissions."
    }

    if os_name == "Darwin":
        graphics = run_cmd("system_profiler SPDisplaysDataType")
        data["gpu_detected"] = "Yes" if graphics != "Not Available" else "Not Available"
        data["graphics_details"] = graphics

    elif os_name == "Linux":
        graphics = run_cmd("lspci | grep -Ei 'vga|3d|display'")
        data["gpu_detected"] = "Yes" if graphics != "Not Available" else "Not Available"
        data["graphics_details"] = graphics

    elif os_name == "Windows":
        graphics = run_cmd("wmic path win32_VideoController get name,adapterram,driverversion,videomodedescription")
        data["gpu_detected"] = "Yes" if graphics != "Not Available" else "Not Available"
        data["graphics_details"] = graphics

    return data
