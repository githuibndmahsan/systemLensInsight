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
            timeout=15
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


def get_storage_info():
    os_name = platform.system()

    partitions_data = []
    total_size = 0
    total_used = 0
    total_free = 0

    for partition in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(partition.mountpoint)

            item = {
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "filesystem": partition.fstype,
                "total_gb": bytes_to_gb(usage.total),
                "used_gb": bytes_to_gb(usage.used),
                "free_gb": bytes_to_gb(usage.free),
                "usage_percent": usage.percent
            }

            partitions_data.append(item)

            total_size += usage.total
            total_used += usage.used
            total_free += usage.free

        except Exception:
            continue

    data = {
        "summary": {
            "total_storage_gb": bytes_to_gb(total_size),
            "used_storage_gb": bytes_to_gb(total_used),
            "free_storage_gb": bytes_to_gb(total_free),
            "partition_count": len(partitions_data)
        },
        "partitions": partitions_data,
        "source": "psutil + OS storage commands",
        "confidence": "High for mounted partitions, Medium for physical disk/SMART details",
        "limitation": "SMART health, SSD wear, and NVMe details may require admin permission or smartmontools."
    }

    if os_name == "Darwin":
        data["physical_storage_overview"] = run_cmd("diskutil list")
        data["apfs_info"] = run_cmd("diskutil apfs list")
        data["storage_from_system_profiler"] = run_cmd("system_profiler SPStorageDataType")
        data["nvme_sata_details"] = run_cmd("system_profiler SPNVMeDataType SPSerialATADataType")
        data["smart_note"] = "For deeper SSD health on macOS, install smartmontools and run smartctl with disk identifier."

    elif os_name == "Linux":
        data["lsblk"] = run_cmd("lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,MODEL,SERIAL")
        data["df"] = run_cmd("df -h")
        data["smart_status"] = run_cmd("sudo smartctl --scan 2>/dev/null || echo 'Not Available - smartmontools/root permission required'")

    elif os_name == "Windows":
        data["diskdrive"] = run_cmd("wmic diskdrive get Model,SerialNumber,Size,MediaType,Status")
        data["logicaldisk"] = run_cmd("wmic logicaldisk get DeviceID,FileSystem,FreeSpace,Size,VolumeName")
        data["smart_status"] = run_cmd("wmic diskdrive get status")

    return data
