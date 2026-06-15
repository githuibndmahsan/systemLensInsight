import platform
import socket
import os
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=8
        )
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_system_info():
    os_name = platform.system()

    data = {
        "device_name": socket.gethostname(),
        "operating_system": os_name,
        "os_version": platform.version(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor() or "Not Available",
        "python_runtime": platform.python_version(),
        "current_user": os.getenv("USER") or os.getenv("USERNAME") or "Not Available",
        "source": "Python platform/socket/os",
        "confidence": "High",
        "limitation": "Some manufacturer-level device information may require OS-specific permissions."
    }

    if os_name == "Darwin":
        data["macos_product_name"] = run_cmd("sw_vers -productName")
        data["macos_product_version"] = run_cmd("sw_vers -productVersion")
        data["macos_build_version"] = run_cmd("sw_vers -buildVersion")
        data["hardware_model"] = run_cmd("sysctl -n hw.model")
        data["hardware_machine"] = run_cmd("uname -m")
        data["serial_number"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Serial Number/{print $2}'")

    elif os_name == "Linux":
        data["linux_distribution"] = run_cmd("cat /etc/os-release | grep PRETTY_NAME | cut -d= -f2 | tr -d '\"'")
        data["kernel"] = run_cmd("uname -r")
        data["machine_id"] = run_cmd("cat /etc/machine-id")

    elif os_name == "Windows":
        data["windows_caption"] = run_cmd("wmic os get Caption /value")
        data["windows_build"] = run_cmd("wmic os get BuildNumber /value")
        data["serial_number"] = run_cmd("wmic bios get serialnumber")

    return data
