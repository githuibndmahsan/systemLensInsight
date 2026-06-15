import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_display_info():
    os_name = platform.system()

    data = {
        "display_detected": "Unknown",
        "panel_type": "LCD/LED - exact panel type may not be exposed by OS",
        "source": "OS display commands",
        "confidence": "Medium",
        "limitation": "Dead pixels, backlight quality, and physical LCD/LED condition require visual/user test."
    }

    if os_name == "Darwin":
        details = run_cmd("system_profiler SPDisplaysDataType")
        data["display_detected"] = "Yes" if details != "Not Available" else "Not Available"
        data["display_details"] = details

    elif os_name == "Linux":
        details = run_cmd("xrandr --query 2>/dev/null || echo 'Not Available'")
        data["display_detected"] = "Yes" if details != "Not Available" else "Not Available"
        data["display_details"] = details

    elif os_name == "Windows":
        details = run_cmd("wmic desktopmonitor get Name,ScreenHeight,ScreenWidth,MonitorType")
        data["display_detected"] = "Yes" if details != "Not Available" else "Not Available"
        data["display_details"] = details

    return data
