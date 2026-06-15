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
            timeout=8
        )
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_cpu_info():
    os_name = platform.system()

    data = {
        "processor_name": platform.processor() or "Not Available",
        "physical_cores": psutil.cpu_count(logical=False) or "Not Available",
        "logical_threads": psutil.cpu_count(logical=True) or "Not Available",
        "current_usage_percent": psutil.cpu_percent(interval=1),
        "source": "psutil/platform + OS commands",
        "confidence": "High",
        "limitation": "Exact CPU model, efficiency/performance cores, and cache details depend on OS permissions."
    }

    freq = psutil.cpu_freq()
    if freq:
        data["current_frequency_mhz"] = round(freq.current, 2)
        data["min_frequency_mhz"] = round(freq.min, 2) if freq.min else "Not Available"
        data["max_frequency_mhz"] = round(freq.max, 2) if freq.max else "Not Available"
    else:
        data["current_frequency_mhz"] = "Not Available"
        data["min_frequency_mhz"] = "Not Available"
        data["max_frequency_mhz"] = "Not Available"

    if os_name == "Darwin":
        data["cpu_brand"] = run_cmd("sysctl -n machdep.cpu.brand_string")
        data["cpu_core_count_sysctl"] = run_cmd("sysctl -n hw.physicalcpu")
        data["cpu_thread_count_sysctl"] = run_cmd("sysctl -n hw.logicalcpu")
        data["cpu_frequency_hz"] = run_cmd("sysctl -n hw.cpufrequency")
        data["cpu_l1_cache"] = run_cmd("sysctl -n hw.l1icachesize")
        data["cpu_l2_cache"] = run_cmd("sysctl -n hw.l2cachesize")
        data["cpu_l3_cache"] = run_cmd("sysctl -n hw.l3cachesize")
        data["chip_brand"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Chip/{print $2}'")
        data["total_cores_reported"] = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Total Number of Cores/{print $2}'")

    elif os_name == "Linux":
        data["cpu_model"] = run_cmd("lscpu | grep 'Model name' | cut -d ':' -f2 | xargs")
        data["cpu_architecture"] = run_cmd("lscpu | grep 'Architecture' | cut -d ':' -f2 | xargs")
        data["cpu_vendor"] = run_cmd("lscpu | grep 'Vendor ID' | cut -d ':' -f2 | xargs")
        data["cpu_cache"] = run_cmd("lscpu | grep 'cache'")

    elif os_name == "Windows":
        data["cpu_model"] = run_cmd("wmic cpu get name")
        data["cpu_manufacturer"] = run_cmd("wmic cpu get manufacturer")
        data["cpu_max_clock_speed"] = run_cmd("wmic cpu get maxclockspeed")
        data["cpu_cores"] = run_cmd("wmic cpu get NumberOfCores")
        data["cpu_threads"] = run_cmd("wmic cpu get NumberOfLogicalProcessors")

    return data
