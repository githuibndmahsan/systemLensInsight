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
            timeout=12
        )
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_battery_info():
    os_name = platform.system()
    battery = psutil.sensors_battery()

    data = {
        "battery_present": battery is not None,
        "source": "psutil + OS battery commands",
        "confidence": "High for charge status, Medium for cycle/health details",
        "limitation": "Battery cycle count and health may depend on operating system permissions and hardware support."
    }

    if battery:
        data["charge_percent"] = battery.percent
        data["power_plugged"] = battery.power_plugged

        if battery.secsleft == psutil.POWER_TIME_UNLIMITED:
            data["time_left"] = "Charging / Unlimited"
        elif battery.secsleft == psutil.POWER_TIME_UNKNOWN:
            data["time_left"] = "Unknown"
        else:
            hours = battery.secsleft // 3600
            minutes = (battery.secsleft % 3600) // 60
            data["time_left"] = f"{hours}h {minutes}m"
    else:
        data["charge_percent"] = "Not Available"
        data["power_plugged"] = "Not Available"
        data["time_left"] = "Not Available"

    if os_name == "Darwin":
        data["macos_battery_summary"] = run_cmd(
            "pmset -g batt"
        )
        data["battery_health_details"] = run_cmd(
            "system_profiler SPPowerDataType"
        )
        data["cycle_count"] = run_cmd(
            "system_profiler SPPowerDataType | awk -F': ' '/Cycle Count/{print $2}'"
        )
        data["condition"] = run_cmd(
            "system_profiler SPPowerDataType | awk -F': ' '/Condition/{print $2}' | head -1"
        )
        data["maximum_capacity"] = run_cmd(
            "system_profiler SPPowerDataType | awk -F': ' '/Maximum Capacity/{print $2}'"
        )

    elif os_name == "Linux":
        data["upower"] = run_cmd(
            "upower -i $(upower -e | grep BAT | head -1) 2>/dev/null || echo 'Not Available'"
        )
        data["battery_sysfs"] = run_cmd(
            "for f in /sys/class/power_supply/BAT*/{manufacturer,model_name,capacity,status,cycle_count,energy_full,energy_full_design}; do echo $f: $(cat $f 2>/dev/null); done"
        )

    elif os_name == "Windows":
        data["battery_status"] = run_cmd(
            "wmic path Win32_Battery get BatteryStatus,EstimatedChargeRemaining,EstimatedRunTime"
        )
        data["battery_full_details"] = run_cmd(
            "wmic path Win32_Battery get /value"
        )

    return data
