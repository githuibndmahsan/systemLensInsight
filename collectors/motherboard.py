import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=12
        )
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_motherboard_info():
    os_name = platform.system()

    data = {
        "board_detected": "Yes",
        "source": "OS hardware commands",
        "confidence": "Medium",
        "limitation": "Exact motherboard repair/replacement history cannot be detected by software."
    }

    if os_name == "Darwin":
        data["hardware_model"] = run_cmd("sysctl -n hw.model")
        data["board_id"] = run_cmd("ioreg -l | grep board-id | awk -F'\\\"' '{print $4}' | head -1")
        data["serial_number"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Serial Number/{print $2}'")
        data["firmware_version"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/System Firmware Version/{print $2}'")
        data["hardware_uuid"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Hardware UUID/{print $2}'")

    elif os_name == "Linux":
        data["board_vendor"] = run_cmd("cat /sys/class/dmi/id/board_vendor 2>/dev/null")
        data["board_name"] = run_cmd("cat /sys/class/dmi/id/board_name 2>/dev/null")
        data["board_version"] = run_cmd("cat /sys/class/dmi/id/board_version 2>/dev/null")
        data["bios_version"] = run_cmd("cat /sys/class/dmi/id/bios_version 2>/dev/null")

    elif os_name == "Windows":
        data["baseboard"] = run_cmd("wmic baseboard get Manufacturer,Product,SerialNumber,Version")
        data["bios"] = run_cmd("wmic bios get Manufacturer,SMBIOSBIOSVersion,SerialNumber")

    return data
