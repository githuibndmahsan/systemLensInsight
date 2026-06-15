from pathlib import Path

Path("collectors").mkdir(exist_ok=True)
Path("templates").mkdir(exist_ok=True)
Path("static/css").mkdir(parents=True, exist_ok=True)
Path("static/js").mkdir(parents=True, exist_ok=True)

# -----------------------------
# Network collector
# -----------------------------
Path("collectors/network.py").write_text(r'''import psutil
import socket
import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=12)
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def family_name(family):
    if family == socket.AF_INET:
        return "IPv4"
    if family == socket.AF_INET6:
        return "IPv6"
    if "AF_LINK" in str(family) or "AF_PACKET" in str(family):
        return "MAC"
    return str(family)


def get_network_info():
    os_name = platform.system()
    interfaces = []
    stats = psutil.net_if_stats()
    addrs = psutil.net_if_addrs()

    for name, addresses in addrs.items():
        item = {
            "interface": name,
            "status": "Up" if stats.get(name) and stats[name].isup else "Down",
            "speed_mbps": stats[name].speed if stats.get(name) else "Not Available",
            "ipv4": "Not Available",
            "ipv6": "Not Available",
            "mac": "Not Available"
        }

        for addr in addresses:
            fam = family_name(addr.family)
            if fam == "IPv4":
                item["ipv4"] = addr.address
            elif fam == "IPv6":
                item["ipv6"] = addr.address
            elif fam == "MAC":
                item["mac"] = addr.address

        interfaces.append(item)

    data = {
        "interfaces": interfaces,
        "source": "psutil network interfaces + OS commands",
        "confidence": "High for IP/MAC/status, Medium for adapter model",
        "limitation": "Adapter model, Wi-Fi generation, Bluetooth version may need OS-specific permissions."
    }

    if os_name == "Darwin":
        data["hardware_ports"] = run_cmd("networksetup -listallhardwareports")
        data["wifi_details"] = run_cmd("system_profiler SPAirPortDataType")
        data["bluetooth_details"] = run_cmd("system_profiler SPBluetoothDataType")
    elif os_name == "Linux":
        data["ip_link"] = run_cmd("ip link")
        data["wifi_details"] = run_cmd("iw dev 2>/dev/null || echo 'Not Available'")
        data["bluetooth_details"] = run_cmd("bluetoothctl show 2>/dev/null || echo 'Not Available'")
    elif os_name == "Windows":
        data["adapters"] = run_cmd("wmic nic where NetEnabled=true get Name,Speed,MACAddress")
        data["ip_config"] = run_cmd("ipconfig /all")

    return data
''')

# -----------------------------
# Peripherals collector
# -----------------------------
Path("collectors/peripherals.py").write_text(r'''import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_peripherals_info():
    os_name = platform.system()

    data = {
        "keyboard": "Software can test key response manually in Keyboard Test page.",
        "mouse_touchpad": "Not Available",
        "webcam": "Not Available",
        "microphone_audio": "Not Available",
        "usb_devices": "Not Available",
        "external_displays": "Check Display/GPU page",
        "source": "OS peripheral commands",
        "confidence": "Medium",
        "limitation": "Physical condition, originality, water damage, and intermittent faults require manual inspection."
    }

    if os_name == "Darwin":
        data["usb_devices"] = run_cmd("system_profiler SPUSBDataType")
        data["camera"] = run_cmd("system_profiler SPCameraDataType")
        data["audio"] = run_cmd("system_profiler SPAudioDataType")
        data["bluetooth_devices"] = run_cmd("system_profiler SPBluetoothDataType")
    elif os_name == "Linux":
        data["usb_devices"] = run_cmd("lsusb 2>/dev/null || echo 'Not Available'")
        data["input_devices"] = run_cmd("cat /proc/bus/input/devices 2>/dev/null || echo 'Not Available'")
        data["audio"] = run_cmd("pactl list short sources 2>/dev/null || echo 'Not Available'")
    elif os_name == "Windows":
        data["usb_devices"] = run_cmd("wmic path Win32_USBControllerDevice get Dependent")
        data["camera_audio"] = run_cmd("wmic path Win32_PnPEntity get Name | findstr /i \"camera audio microphone keyboard mouse\"")

    return data
''')

# -----------------------------
# Cooling collector
# -----------------------------
Path("collectors/cooling.py").write_text(r'''import psutil
import platform
import subprocess


def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        output = result.stdout.strip()
        return output if output else "Not Available"
    except Exception:
        return "Not Available"


def get_cooling_info():
    temps = {}
    fans = {}

    try:
        temps = psutil.sensors_temperatures() or {}
    except Exception:
        temps = {}

    try:
        fans = psutil.sensors_fans() or {}
    except Exception:
        fans = {}

    os_name = platform.system()

    data = {
        "temperature_sensors": temps if temps else "Not Available",
        "fan_sensors": fans if fans else "Not Available",
        "cooling_score": "Not Available",
        "overheating_risk": "Not Available",
        "thermal_throttling": "Not Available",
        "source": "psutil sensors + OS commands",
        "confidence": "Low to Medium",
        "limitation": "Many laptops hide fan speed and temperature sensors. Accurate thermal analysis may require elevated local agent."
    }

    if temps:
        collected = []
        for sensor_group in temps.values():
            for sensor in sensor_group:
                if sensor.current:
                    collected.append(sensor.current)

        if collected:
            avg = sum(collected) / len(collected)
            if avg < 65:
                data["cooling_score"] = "Good"
                data["overheating_risk"] = "Low"
            elif avg < 85:
                data["cooling_score"] = "Fair"
                data["overheating_risk"] = "Medium"
            else:
                data["cooling_score"] = "Needs Attention"
                data["overheating_risk"] = "High"

    if os_name == "Darwin":
        data["thermal_pressure"] = run_cmd("pmset -g therm 2>/dev/null || echo 'Not Available'")
    elif os_name == "Linux":
        data["thermal_zones"] = run_cmd("for z in /sys/class/thermal/thermal_zone*/temp; do echo $z: $(cat $z 2>/dev/null); done")
    elif os_name == "Windows":
        data["thermal_note"] = "Windows thermal/fan data usually requires WMI/OpenHardwareMonitor/local agent."

    return data
''')

# -----------------------------
# Rewrite app.py cleanly
# -----------------------------
Path("app.py").write_text(r'''from flask import Flask, jsonify, render_template
import platform
import os

from collectors.system import get_system_info
from collectors.cpu import get_cpu_info
from collectors.ram import get_ram_info
from collectors.storage import get_storage_info
from collectors.battery import get_battery_info
from collectors.motherboard import get_motherboard_info
from collectors.gpu import get_gpu_info
from collectors.display import get_display_info
from collectors.network import get_network_info
from collectors.peripherals import get_peripherals_info
from collectors.cooling import get_cooling_info

app = Flask(__name__)


def detect_runtime():
    is_cloud = (
        os.environ.get("VERCEL") == "1"
        or os.environ.get("NETLIFY") == "true"
        or os.environ.get("CODESPACES") == "true"
        or os.getcwd().startswith("/workspaces")
        or os.getcwd().startswith("/var/task")
    )

    return {
        "mode": "cloud_demo" if is_cloud else "local_live_scan",
        "can_scan_real_user_device": not is_cloud,
        "runtime_os": platform.system(),
        "message": (
            "Cloud demo mode: this deployment cannot scan the visitor's personal computer. Run SystemLens locally or use a local agent."
            if is_cloud else
            "Local live scan mode: SystemLens is scanning this machine's accessible hardware."
        )
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/environment")
def environment():
    return jsonify(detect_runtime())


@app.route("/api/scan")
def scan():
    data = {
        "environment": detect_runtime(),
        "system": get_system_info(),
        "cpu": get_cpu_info(),
        "ram": get_ram_info(),
        "storage": get_storage_info(),
        "battery": get_battery_info(),
        "motherboard": get_motherboard_info(),
        "gpu": get_gpu_info(),
        "display": get_display_info(),
        "network": get_network_info(),
        "peripherals": get_peripherals_info(),
        "cooling": get_cooling_info()
    }

    return jsonify(data)


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "app": "SystemLens",
        "mode": detect_runtime()["mode"]
    })


if __name__ == "__main__":
    print("Starting SystemLens at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
''')

# -----------------------------
# Rewrite index.html
# -----------------------------
Path("templates/index.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>SystemLens | Hardware Intelligence Platform</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="/static/css/style.css?v=900">
</head>
<body>
    <div class="app-shell">
        <aside class="sidebar">
            <div class="brand">
                <div class="brand-icon">SL</div>
                <div>
                    <h1>System<span>Lens</span></h1>
                    <p>Hardware Intelligence</p>
                </div>
            </div>

            <div class="side-group">
                <p>Overview</p>
                <button class="nav-item active" data-page="dashboard">Dashboard</button>
                <button class="nav-item" data-page="history">Scan History</button>
            </div>

            <div class="side-group">
                <p>Level 1 — Basic</p>
                <button class="nav-item" data-page="basic">Basic Info</button>
            </div>

            <div class="side-group">
                <p>Level 2 — Hardware</p>
                <button class="nav-item" data-page="hardware">Hardware Details</button>
                <button class="nav-item" data-page="board">Motherboard & BIOS</button>
                <button class="nav-item" data-page="gpu">GPU Analysis</button>
                <button class="nav-item" data-page="network">Network</button>
                <button class="nav-item" data-page="peripherals">Peripherals</button>
            </div>

            <div class="side-group">
                <p>Level 3 — Diagnostics</p>
                <button class="nav-item" data-page="health">Health Diagnostics</button>
                <button class="nav-item" data-page="cooling">Cooling System</button>
            </div>

            <div class="side-group">
                <p>Intelligence</p>
                <button class="nav-item" data-page="performance">Performance</button>
                <button class="nav-item" data-page="upgrade">Upgrade Intelligence</button>
                <button class="nav-item" data-page="skills">Skill Suitability</button>
                <button class="nav-item" data-page="reports">Reports</button>
            </div>

            <div class="side-group">
                <p>Device Tests</p>
                <button class="nav-item" data-page="keyboard">Keyboard Test</button>
                <button class="nav-item" data-page="displaytest">Display Test</button>
            </div>

            <div class="side-group">
                <p>Tools</p>
                <button class="nav-item" data-page="settings">Settings</button>
            </div>

            <div class="sidebar-note">
                <strong>No Fake Specs</strong>
                <span>Unavailable values are shown as Not Available, Restricted, or Requires Agent.</span>
            </div>
        </aside>

        <main class="main-content">
            <header class="topbar">
                <div>
                    <h2 id="pageTitle">SystemLens Dashboard</h2>
                    <p id="pageSubtitle">Run a live scan to analyze this machine.</p>
                </div>
                <button id="scanBtn" class="primary-btn">New Scan</button>
            </header>

            <section id="environmentBanner" class="environment-banner">
                Checking runtime environment...
            </section>

            <section class="hero-grid">
                <div class="hero-card">
                    <span class="label">Device</span>
                    <h3 id="deviceName">Not scanned</h3>
                    <p id="osName">Run scan first.</p>
                </div>

                <div class="metric-card">
                    <span class="label">CPU</span>
                    <h3 id="cpuSummary">--</h3>
                    <p id="cpuUsage">Usage: --</p>
                </div>

                <div class="metric-card">
                    <span class="label">RAM</span>
                    <h3 id="ramSummary">--</h3>
                    <p id="ramUsage">Usage: --</p>
                </div>

                <div class="metric-card">
                    <span class="label">Storage</span>
                    <h3 id="storageSummary">--</h3>
                    <p id="storageUsage">Free: --</p>
                </div>
            </section>

            <section id="contentArea" class="content-area">
                <div class="empty-state">
                    <h3>Ready for Live Scan</h3>
                    <p>Click New Scan to unlock all pages: Basic, Hardware Details, Health, Keyboard Test, Display Test, Skill Suitability, and Reports.</p>
                </div>
            </section>
        </main>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
    <script src="/static/js/app.js?v=900"></script>
</body>
</html>
''')

# -----------------------------
# Rewrite app.js
# -----------------------------
Path("static/js/app.js").write_text(r'''let latestScan = null;

let scanHistory = [];
let keyboardState = {
    tested: false,
    tested_keys: [],
    key_count: 0,
    status: "Not Tested"
};

const REQUIRED_KEYS = [
    "Escape","F1","F2","F3","F4","F5","F6","F7","F8","F9","F10","F11","F12",
    "`","1","2","3","4","5","6","7","8","9","0","-","=","Backspace",
    "Tab","q","w","e","r","t","y","u","i","o","p","[","]","\\",
    "CapsLock","a","s","d","f","g","h","j","k","l",";","'","Enter",
    "Shift","z","x","c","v","b","n","m",",",".","/",
    "Control","Meta","Alt"," ","ArrowLeft","ArrowUp","ArrowDown","ArrowRight"
];

const SKILLS = {
    "Office Work": { cpu: 2, ram: 4, storage: 20, gpu: false },
    "Online Classes": { cpu: 2, ram: 4, storage: 20, gpu: false },
    "Programming": { cpu: 4, ram: 8, storage: 40, gpu: false },
    "Web Development": { cpu: 4, ram: 8, storage: 50, gpu: false },
    "Mobile Development": { cpu: 6, ram: 16, storage: 80, gpu: false },
    "Graphic Design": { cpu: 6, ram: 16, storage: 80, gpu: true },
    "UI/UX Design": { cpu: 4, ram: 8, storage: 50, gpu: false },
    "Video Editing": { cpu: 8, ram: 16, storage: 100, gpu: true },
    "Gaming": { cpu: 6, ram: 16, storage: 100, gpu: true },
    "Cybersecurity": { cpu: 4, ram: 8, storage: 60, gpu: false },
    "AI / Machine Learning": { cpu: 8, ram: 16, storage: 100, gpu: true },
    "Business Use": { cpu: 2, ram: 4, storage: 20, gpu: false },
    "Enterprise Deployment": { cpu: 8, ram: 16, storage: 100, gpu: false }
};

const scanBtn = document.getElementById("scanBtn");
const contentArea = document.getElementById("contentArea");
const pageTitle = document.getElementById("pageTitle");
const pageSubtitle = document.getElementById("pageSubtitle");
const environmentBanner = document.getElementById("environmentBanner");

function v(x) {
    if (x === null || x === undefined || x === "") return "Not Available";
    return x;
}

function esc(x) {
    return String(v(x))
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;");
}

function short(x, n = 600) {
    x = String(v(x));
    return x.length > n ? x.slice(0, n) + "..." : x;
}

function setTitle(title, subtitle) {
    pageTitle.textContent = title;
    pageSubtitle.textContent = subtitle;
}

function setActive(page) {
    document.querySelectorAll(".nav-item").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.page === page);
    });
}

function needScan() {
    if (!latestScan) {
        alert("Please click New Scan first.");
        return false;
    }
    return true;
}

function row(k, val, conf = "~ Data") {
    return `
        <div class="info-row">
            <span class="info-key">${esc(k)}</span>
            <span class="info-value">${esc(val)}</span>
            <span class="confidence">${esc(conf)}</span>
        </div>
    `;
}

function card(title, rows, note = "") {
    return `
        <div class="info-card">
            <h3>${title}</h3>
            <div class="info-table">${rows}</div>
            ${note ? `<p class="card-note">${note}</p>` : ""}
        </div>
    `;
}

function pill(text, type = "neutral") {
    return `<span class="pill ${type}">${text}</span>`;
}

function objRows(obj, limit = 900) {
    return Object.entries(obj || {})
        .map(([k, val]) => {
            const value = typeof val === "object" ? JSON.stringify(val, null, 2) : val;
            return row(k, short(value, limit));
        })
        .join("");
}

function renderEnvironment(env) {
    if (!env) return;
    environmentBanner.textContent = env.message || "Environment detected.";
    environmentBanner.className = env.mode === "cloud_demo"
        ? "environment-banner warning"
        : "environment-banner success";
}

function renderTopSummary(d) {
    document.getElementById("deviceName").textContent = v(d.system?.device_name);
    document.getElementById("osName").textContent = `${v(d.system?.operating_system)} ${v(d.system?.os_release)}`;
    document.getElementById("cpuSummary").textContent = v(d.cpu?.cpu_brand || d.cpu?.processor_name);
    document.getElementById("cpuUsage").textContent = `Usage: ${v(d.cpu?.current_usage_percent)}%`;
    document.getElementById("ramSummary").textContent = `${v(d.ram?.total_ram_gb)} GB`;
    document.getElementById("ramUsage").textContent = `Usage: ${v(d.ram?.ram_usage_percent)}%`;
    document.getElementById("storageSummary").textContent = `${v(d.storage?.summary?.total_storage_gb)} GB`;
    document.getElementById("storageUsage").textContent = `Free: ${v(d.storage?.summary?.free_storage_gb)} GB`;
}

function renderDashboard() {
    setActive("dashboard");
    setTitle("SystemLens Dashboard", "Three-level hardware intelligence, diagnostics, device tests, and suitability scoring.");

    if (!latestScan) {
        contentArea.innerHTML = `
            <div class="empty-state">
                <h3>Start with New Scan</h3>
                <p>This app will scan accessible live hardware and unlock every page.</p>
            </div>
        `;
        return;
    }

    renderBasic();
}

function renderHistory() {
    setActive("history");
    setTitle("Scan History", "Temporary browser-session scan history. Database can be added later.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("History", scanHistory.length ? scanHistory.map((s, i) => row(`Scan ${i + 1}`, s.time)).join("") : row("History", "No saved scans in this session"))}
        </div>
    `;
}

function renderBasic() {
    if (!needScan()) return;
    setActive("basic");
    setTitle("Basic System Overview", "Level 1 — Quick inspection for general users, buyers, and sellers.");

    const d = latestScan;

    contentArea.innerHTML = `
        <div class="info-banner">ℹ Level 1: Basic Overview — fast summary of core specifications.</div>
        <div class="card-grid">
            ${card("Device Information",
                row("Device Name", d.system?.device_name) +
                row("Hardware Model", d.system?.hardware_model) +
                row("Serial Number", d.system?.serial_number) +
                row("Architecture", d.system?.architecture)
            )}

            ${card("Operating System",
                row("OS Name", d.system?.operating_system) +
                row("Version", d.system?.os_version) +
                row("Release", d.system?.os_release) +
                row("Runtime", d.system?.python_runtime)
            )}

            ${card("Processor",
                row("CPU Name", d.cpu?.cpu_brand || d.cpu?.processor_name) +
                row("Physical Cores", d.cpu?.physical_cores) +
                row("Threads", d.cpu?.logical_threads) +
                row("Current Usage", `${v(d.cpu?.current_usage_percent)}%`)
            )}

            ${card("Memory",
                row("Installed RAM", `${v(d.ram?.total_ram_gb)} GB`) +
                row("Available RAM", `${v(d.ram?.available_ram_gb)} GB`) +
                row("Used RAM", `${v(d.ram?.used_ram_gb)} GB`) +
                row("Usage", `${v(d.ram?.ram_usage_percent)}%`)
            )}

            ${card("Storage",
                row("Capacity", `${v(d.storage?.summary?.total_storage_gb)} GB`) +
                row("Available", `${v(d.storage?.summary?.free_storage_gb)} GB`) +
                row("Used", `${v(d.storage?.summary?.used_storage_gb)} GB`) +
                row("Partitions", d.storage?.summary?.partition_count)
            )}

            ${card("Graphics",
                row("GPU Detected", d.gpu?.gpu_detected) +
                row("GPU Details", short(d.gpu?.graphics_details, 350))
            )}

            ${card("Display",
                row("Display Detected", d.display?.display_detected) +
                row("Panel Type", d.display?.panel_type) +
                row("Display Details", short(d.display?.display_details, 350))
            )}

            ${card("Battery",
                row("Battery Present", d.battery?.battery_present) +
                row("Charge", `${v(d.battery?.charge_percent)}%`) +
                row("Cycle Count", d.battery?.cycle_count) +
                row("Condition", d.battery?.condition) +
                row("Maximum Capacity", d.battery?.maximum_capacity)
            )}
        </div>
    `;
}

function renderHardware() {
    if (!needScan()) return;
    setActive("hardware");
    setTitle("Hardware Details", "Level 2 — Deep hardware intelligence for IT teams and technicians.");

    const d = latestScan;

    contentArea.innerHTML = `
        <div class="info-banner">ℹ Level 2: Deep Hardware Intelligence — some fields require elevated permissions or a local agent.</div>
        <div class="card-grid">
            ${card("CPU — Deep Analysis",
                row("Model", d.cpu?.cpu_brand || d.cpu?.processor_name) +
                row("Physical Cores", d.cpu?.physical_cores) +
                row("Threads", d.cpu?.logical_threads) +
                row("Current Frequency", d.cpu?.current_frequency_mhz) +
                row("L1 Cache", d.cpu?.cpu_l1_cache) +
                row("L2 Cache", d.cpu?.cpu_l2_cache) +
                row("L3 Cache", d.cpu?.cpu_l3_cache)
            )}

            ${card("Memory — Deep Analysis",
                row("Total", `${v(d.ram?.total_ram_gb)} GB`) +
                row("Available", `${v(d.ram?.available_ram_gb)} GB`) +
                row("Used", `${v(d.ram?.ram_usage_percent)}%`) +
                row("Memory Profiler", short(d.ram?.memory_from_system_profiler || d.ram?.memory_modules, 900))
            )}

            ${card("Storage — Deep Analysis",
                row("Capacity", `${v(d.storage?.summary?.total_storage_gb)} GB`) +
                row("Available", `${v(d.storage?.summary?.free_storage_gb)} GB`) +
                row("Physical Overview", short(d.storage?.physical_storage_overview || d.storage?.lsblk, 900)) +
                row("NVMe/SATA", short(d.storage?.nvme_sata_details, 900)) +
                row("SMART", d.storage?.smart_note || d.storage?.smart_status)
            )}

            ${card("Display — Deep Analysis",
                row("Detected", d.display?.display_detected) +
                row("Panel Type", d.display?.panel_type) +
                row("Details", short(d.display?.display_details, 900))
            )}
        </div>
    `;
}

function renderBoard() {
    if (!needScan()) return;
    setActive("board");
    setTitle("Motherboard & BIOS", "Level 2 — Motherboard identity, chipset hints, firmware, and BIOS configuration.");

    contentArea.innerHTML = `
        <div class="warning-box">
            <strong>⚠ Elevated Access May Be Required</strong>
            <p>Serial number, BIOS security, TPM and full board details may require administrator-level local agent.</p>
        </div>
        <div class="card-grid">
            ${card("Motherboard Identity", objRows(latestScan.motherboard))}
        </div>
    `;
}

function renderGpu() {
    if (!needScan()) return;
    setActive("gpu");
    setTitle("GPU Analysis", "Integrated/dedicated GPU detection, graphics evidence, and performance limitations.");

    const d = latestScan;

    contentArea.innerHTML = `
        <div class="gpu-hero">
            <h3>${v(d.gpu?.gpu_detected) === "Yes" ? "GPU Detected" : "GPU Not Fully Detected"}</h3>
            <p>${short(d.gpu?.graphics_details, 250)}</p>
        </div>
        <div class="card-grid">
            ${card("GPU Deep Analysis", objRows(d.gpu))}
            ${card("Display Link", objRows(d.display))}
        </div>
    `;
}

function renderNetwork() {
    if (!needScan()) return;
    setActive("network");
    setTitle("Network Analysis", "Wi-Fi, Ethernet, Bluetooth adapter details and live interface status.");

    const interfaces = latestScan.network?.interfaces || [];

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Detected Interfaces", interfaces.map(i =>
                row(i.interface, `Status: ${i.status} | IPv4: ${i.ipv4} | MAC: ${i.mac} | Speed: ${i.speed_mbps} Mbps`)
            ).join(""))}
            ${card("Wi-Fi / Bluetooth Evidence",
                row("Wi-Fi Details", short(latestScan.network?.wifi_details, 900)) +
                row("Bluetooth Details", short(latestScan.network?.bluetooth_details, 900)) +
                row("Hardware Ports", short(latestScan.network?.hardware_ports, 900))
            )}
        </div>
    `;
}

function renderPeripherals() {
    if (!needScan()) return;
    setActive("peripherals");
    setTitle("Peripheral Devices", "Keyboard, mouse, webcam, audio, USB devices, and external hardware.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Built-in / Connected Peripherals", objRows(latestScan.peripherals))}
        </div>
    `;
}

function calculateHealth() {
    const d = latestScan;
    const ram = Number(d.ram?.ram_usage_percent || 0);
    const total = Number(d.storage?.summary?.total_storage_gb || 0);
    const used = Number(d.storage?.summary?.used_storage_gb || 0);
    const storage = total > 0 ? Math.round((used / total) * 100) : 0;

    let score = 100;
    if (ram > 85) score -= 20;
    else if (ram > 70) score -= 10;

    if (storage > 90) score -= 25;
    else if (storage > 80) score -= 12;

    if (keyboardState.tested && keyboardState.key_count < 20) score -= 5;

    let status = "Good";
    if (score < 60) status = "Needs Attention";
    else if (score < 80) status = "Fair";

    return { score, status, ram, storage };
}

function renderHealth() {
    if (!needScan()) return;
    setActive("health");
    setTitle("Health Diagnostics", "Level 3 — Storage, RAM, battery, display, keyboard, and risk indicators.");

    const h = calculateHealth();
    const d = latestScan;

    contentArea.innerHTML = `
        <div class="health-score-card">
            <span class="label">Overall Health Score</span>
            <h1>${h.score}/100</h1>
            ${pill(h.status, h.score >= 80 ? "pass" : h.score >= 60 ? "warn" : "fail")}
            <p>Software-based estimate only. Physical inspection is still required.</p>
        </div>

        <div class="card-grid">
            ${card("RAM Health", row("Usage", `${h.ram}%`) + row("Status", h.ram > 85 ? "High Usage" : "Normal"))}
            ${card("Storage Health", row("Usage", `${h.storage}%`) + row("Status", h.storage > 90 ? "Low Space" : "Normal"))}
            ${card("Battery Health",
                row("Charge", `${v(d.battery?.charge_percent)}%`) +
                row("Cycle Count", d.battery?.cycle_count) +
                row("Condition", d.battery?.condition) +
                row("Maximum Capacity", d.battery?.maximum_capacity)
            )}
            ${card("Keyboard Health",
                row("Tested", keyboardState.tested ? "Yes" : "No") +
                row("Keys Tested", keyboardState.key_count) +
                row("Status", keyboardState.status)
            )}
        </div>
    `;
}

function renderCooling() {
    if (!needScan()) return;
    setActive("cooling");
    setTitle("Cooling System Assessment", "Thermal performance, fan speed, and overheating risk analysis.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Cooling Assessment", objRows(latestScan.cooling))}
        </div>
        <div class="warning-box">
            <strong>ℹ Cooling Data Accuracy</strong>
            <p>Fan speed and temperature sensors are often restricted. Use local elevated agent for verified cooling diagnostics.</p>
        </div>
    `;
}

function renderPerformance() {
    if (!needScan()) return;
    setActive("performance");
    setTitle("Performance", "Basic performance interpretation from CPU, RAM, storage, GPU and usage indicators.");

    const h = calculateHealth();

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Performance Summary",
                row("Overall Score", `${h.score}/100`) +
                row("CPU Usage", `${v(latestScan.cpu?.current_usage_percent)}%`) +
                row("RAM Usage", `${v(latestScan.ram?.ram_usage_percent)}%`) +
                row("Storage Usage", `${h.storage}%`) +
                row("GPU", latestScan.gpu?.gpu_detected)
            )}
        </div>
    `;
}

function renderUpgrade() {
    if (!needScan()) return;
    setActive("upgrade");
    setTitle("Upgrade Intelligence", "Practical upgrade guidance based on detected hardware limitations.");

    const ram = Number(latestScan.ram?.total_ram_gb || 0);
    const free = Number(latestScan.storage?.summary?.free_storage_gb || 0);
    const gpu = String(latestScan.gpu?.gpu_detected || "").toLowerCase().includes("yes");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Upgrade Recommendations",
                row("RAM", ram < 16 ? "Upgrade to 16GB+ recommended for heavy workloads" : "RAM looks sufficient for common workloads") +
                row("Storage", free < 50 ? "Free storage is low; clean files or upgrade SSD" : "Storage free space looks acceptable") +
                row("GPU", gpu ? "GPU detected. Check GPU page for limits." : "No dedicated GPU detected; heavy gaming/AI/video may be limited") +
                row("Note", "Recommendations are based only on software-detected values.")
            )}
        </div>
    `;
}

function markKey(key) {
    if (!keyboardState.tested_keys.includes(key)) {
        keyboardState.tested_keys.push(key);
    }
    keyboardState.tested = keyboardState.tested_keys.length > 0;
    keyboardState.key_count = keyboardState.tested_keys.length;
    keyboardState.status = "Keyboard Response Working";
    renderKeyboard();
}

function renderKeyboard() {
    if (!needScan()) return;
    setActive("keyboard");
    setTitle("Keyboard Test", "Interactive key response test — press keys or click to mark tested.");

    const tested = new Set(keyboardState.tested_keys);
    const pct = Math.round((keyboardState.key_count / REQUIRED_KEYS.length) * 100);

    contentArea.innerHTML = `
        <div class="keyboard-panel">
            <div class="keyboard-header">
                <h3>Interactive Key Tester</h3>
                <div>
                    ${pill(`${keyboardState.key_count} Tested`, "pass")}
                    ${pill(`${REQUIRED_KEYS.length - keyboardState.key_count} Remaining`, "neutral")}
                    ${pill(`${pct}%`, "neutral")}
                </div>
            </div>

            <div class="keyboard-progress">
                <span style="width:${pct}%"></span>
            </div>

            <div class="keyboard-grid">
                ${REQUIRED_KEYS.map(k => `
                    <button class="key ${tested.has(k) ? "tested" : ""}" data-key="${esc(k)}">
                        ${k === " " ? "Space" : esc(k)}
                    </button>
                `).join("")}
            </div>

            <p class="muted">Click keys or type on your keyboard. Green = tested.</p>
        </div>

        <div class="warning-box">
            <strong>⚠ Physical Condition Cannot Be Confirmed</strong>
            <p>Software verifies key response only. Keyboard originality, water damage, and physical wear require manual inspection.</p>
        </div>
    `;

    document.querySelectorAll(".key").forEach(btn => {
        btn.addEventListener("click", () => markKey(btn.dataset.key));
    });
}

window.addEventListener("keydown", (e) => {
    if (!latestScan) return;
    const active = document.querySelector(".nav-item.active")?.dataset.page;
    if (active === "keyboard") {
        e.preventDefault();
        markKey(e.key);
    }
});

function renderDisplayTest() {
    if (!needScan()) return;
    setActive("displaytest");
    setTitle("Display Test", "Visual inspection tools — dead pixels, burn-in, backlight uniformity, color accuracy.");

    contentArea.innerHTML = `
        <div class="display-card">
            <h3>Test Patterns — Click to Fullscreen</h3>
            <div class="display-test-grid">
                <button class="display-box white" data-color="#ffffff">White</button>
                <button class="display-box black" data-color="#000000">Black</button>
                <button class="display-box red" data-color="#dc2626">Red</button>
                <button class="display-box green" data-color="#16a34a">Green</button>
                <button class="display-box blue" data-color="#2563eb">Blue</button>
                <button class="display-box cyan" data-color="#0891b2">Cyan</button>
                <button class="display-box gradient" data-color="gradient">Gradient</button>
                <button class="display-box gray" data-color="#6b7280">Gray</button>
                <button class="display-box black" data-color="#000000">Dead Pixel</button>
                <button class="display-box backlight" data-color="#050505">Backlight</button>
            </div>
        </div>

        <div class="card-grid">
            ${card("Detected Display Data", objRows(latestScan.display))}
        </div>

        <div class="warning-box">
            <strong>Manual Display Inspection Required</strong>
            <p>Check dead pixels, lines, flicker, pressure marks, backlight bleeding and uneven brightness.</p>
        </div>
    `;

    document.querySelectorAll(".display-box").forEach(btn => {
        btn.addEventListener("click", () => {
            const color = btn.dataset.color;
            const overlay = document.createElement("div");
            overlay.className = "fullscreen-test";
            overlay.innerHTML = `<span>Click to exit</span>`;

            if (color === "gradient") {
                overlay.style.background = "linear-gradient(90deg, #000, #fff)";
            } else {
                overlay.style.background = color;
            }

            document.body.appendChild(overlay);
            overlay.addEventListener("click", () => overlay.remove());
        });
    });
}

function evaluateSkill(name) {
    const req = SKILLS[name];
    const d = latestScan;

    const cpu = Number(d.cpu?.logical_threads || d.cpu?.physical_cores || 0);
    const ram = Number(d.ram?.total_ram_gb || 0);
    const free = Number(d.storage?.summary?.free_storage_gb || 0);
    const gpu = String(d.gpu?.gpu_detected || "").toLowerCase().includes("yes");
    const display = String(d.display?.display_detected || "").toLowerCase().includes("yes");

    return [
        ["CPU", `${req.cpu}+ practical threads/cores`, cpu || "Not Available", "Live CPU", cpu >= req.cpu],
        ["RAM", `${req.ram} GB minimum`, `${ram} GB`, "Live RAM", ram >= req.ram],
        ["Storage", `${req.storage} GB free minimum`, `${free} GB free`, "Live Storage", free >= req.storage],
        ["Display", "Detected display", display ? "Detected" : "Not Available", "Display Scan", display],
        ["GPU", req.gpu ? "GPU recommended/required" : "Not required", gpu ? "Detected" : "Not Detected", "GPU Scan", req.gpu ? gpu : true]
    ];
}

function renderSkills(selected = "Web Development") {
    if (!needScan()) return;
    setActive("skills");
    setTitle("Skill Suitability Check", "Compare hardware against minimum requirements for 13 professional use cases.");

    const checks = evaluateSkill(selected);
    const passCount = checks.filter(x => x[4]).length;
    const full = passCount === checks.length;

    contentArea.innerHTML = `
        <div class="skill-selector">
            <h3>Select Use Case</h3>
            <div class="skill-grid">
                ${Object.keys(SKILLS).map(name => `
                    <button class="skill-btn ${name === selected ? "active" : ""}" data-skill="${name}">
                        ${name}
                    </button>
                `).join("")}
            </div>
        </div>

        <div class="compat-card">
            <div class="compat-header">
                <h3>${selected} — Compatibility Report</h3>
                <div>
                    ${pill(full ? "Fully Compatible" : "Partial / Needs Upgrade", full ? "pass" : "warn")}
                    ${pill(`${passCount} Pass`, "neutral")}
                </div>
            </div>

            <div class="compat-table">
                <div class="compat-row header">
                    <span>Requirement</span>
                    <span>Minimum Needed</span>
                    <span>Detected Hardware</span>
                    <span>Data Source</span>
                    <span>Result</span>
                </div>

                ${checks.map(c => `
                    <div class="compat-row">
                        <span>${esc(c[0])}</span>
                        <span>${esc(c[1])}</span>
                        <span>${esc(c[2])}</span>
                        <span>${esc(c[3])}</span>
                        <span>${c[4] ? pill("✓ Pass", "pass") : pill("Needs Upgrade", "fail")}</span>
                    </div>
                `).join("")}
            </div>

            <div class="${full ? "success-box" : "warning-box"}">
                <strong>${full ? "✅ Fully Compatible" : "⚠ Upgrade Recommended"}</strong>
                <p>${full ? `All minimum requirements for ${selected} are met.` : `Some requirements for ${selected} need attention.`}</p>
            </div>
        </div>

        <div class="info-banner">
            ℹ About Skill Checks — checks use live detected values. Missing values are not guessed.
        </div>
    `;

    document.querySelectorAll(".skill-btn").forEach(btn => {
        btn.addEventListener("click", () => renderSkills(btn.dataset.skill));
    });
}

function buildReport() {
    const d = latestScan;
    const h = calculateHealth();

    return `
        <div id="printReport" class="print-report">
            <div class="report-header">
                <div class="report-logo">
                    <div class="report-logo-mark">SL</div>
                    <div>
                        <h2>SystemLens</h2>
                        <p>Professional Hardware Intelligence Report</p>
                    </div>
                </div>
                <div class="report-meta">
                    Generated: ${new Date().toLocaleString()}<br>
                    Mode: ${v(d.environment?.mode)}
                </div>
            </div>

            <h1>Hardware Inspection Report</h1>
            <p class="report-subtitle">Basic specs, detailed specs, health specs, keyboard test, display test, and skill suitability summary.</p>

            <div class="report-grid">
                ${card("CPU & Cache",
                    row("Processor", d.cpu?.cpu_brand || d.cpu?.processor_name) +
                    row("Physical Cores", d.cpu?.physical_cores) +
                    row("Logical Threads", d.cpu?.logical_threads) +
                    row("L1 Cache", d.cpu?.cpu_l1_cache) +
                    row("L2 Cache", d.cpu?.cpu_l2_cache) +
                    row("L3 Cache", d.cpu?.cpu_l3_cache)
                )}
                ${card("Board / BIOS", objRows(d.motherboard))}
                ${card("RAM",
                    row("Total", `${v(d.ram?.total_ram_gb)} GB`) +
                    row("Available", `${v(d.ram?.available_ram_gb)} GB`) +
                    row("Usage", `${v(d.ram?.ram_usage_percent)}%`)
                )}
                ${card("SSD / Storage",
                    row("Total", `${v(d.storage?.summary?.total_storage_gb)} GB`) +
                    row("Used", `${v(d.storage?.summary?.used_storage_gb)} GB`) +
                    row("Free", `${v(d.storage?.summary?.free_storage_gb)} GB`)
                )}
                ${card("LCD / LED",
                    row("Detected", d.display?.display_detected) +
                    row("Panel Type", d.display?.panel_type) +
                    row("Details", short(d.display?.display_details, 450))
                )}
                ${card("Battery",
                    row("Present", d.battery?.battery_present) +
                    row("Charge", `${v(d.battery?.charge_percent)}%`) +
                    row("Cycle Count", d.battery?.cycle_count) +
                    row("Condition", d.battery?.condition)
                )}
                ${card("GPU",
                    row("Available", d.gpu?.gpu_detected) +
                    row("Specs", short(d.gpu?.graphics_details, 450))
                )}
                ${card("Health + Keyboard",
                    row("Health Score", `${h.score}/100`) +
                    row("Health Status", h.status) +
                    row("Keyboard Tested", keyboardState.tested ? "Yes" : "No") +
                    row("Keys Tested", keyboardState.key_count) +
                    row("Keyboard Status", keyboardState.status)
                )}
            </div>
        </div>
    `;
}

function renderReports() {
    if (!needScan()) return;
    setActive("reports");
    setTitle("Reports", "Export report as JSON, PDF, PNG or print.");

    contentArea.innerHTML = `
        <div class="report-actions">
            <button id="jsonBtn" class="primary-btn small-btn">Download JSON</button>
            <button id="pdfBtn" class="primary-btn small-btn">Download PDF</button>
            <button id="pngBtn" class="primary-btn small-btn">Download PNG</button>
            <button onclick="window.print()" class="primary-btn small-btn">Print</button>
        </div>
        ${buildReport()}
    `;

    document.getElementById("jsonBtn").addEventListener("click", downloadJson);
    document.getElementById("pdfBtn").addEventListener("click", downloadPdf);
    document.getElementById("pngBtn").addEventListener("click", downloadPng);
}

function renderSettings() {
    setActive("settings");
    setTitle("Settings", "SystemLens runtime and deployment safety settings.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Deployment Safety",
                row("Cloud Scanning", "Cloud deployments cannot scan visitor laptop hardware") +
                row("Recommended Architecture", "Local Agent + Cloud Dashboard") +
                row("Database", "Not required for live scan; Supabase/PostgreSQL later for history")
            )}
        </div>
    `;
}

function downloadJson() {
    const data = {
        ...latestScan,
        keyboard_test: keyboardState,
        health: calculateHealth()
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `systemlens-report-${Date.now()}.json`;
    a.click();
}

async function downloadPng() {
    const report = document.getElementById("printReport");
    const canvas = await html2canvas(report, { backgroundColor: "#ffffff", scale: 2 });
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = `systemlens-report-${Date.now()}.png`;
    a.click();
}

async function downloadPdf() {
    const report = document.getElementById("printReport");
    const canvas = await html2canvas(report, { backgroundColor: "#ffffff", scale: 2 });

    const img = canvas.toDataURL("image/png");
    const { jsPDF } = window.jspdf;
    const pdf = new jsPDF("p", "mm", "a4");

    const w = 210;
    const h = (canvas.height * w) / canvas.width;

    let y = 0;
    let left = h;

    pdf.addImage(img, "PNG", 0, y, w, h);
    left -= 297;

    while (left > 0) {
        y = left - h;
        pdf.addPage();
        pdf.addImage(img, "PNG", 0, y, w, h);
        left -= 297;
    }

    pdf.save(`systemlens-report-${Date.now()}.pdf`);
}

async function runScan() {
    scanBtn.disabled = true;
    scanBtn.textContent = "Scanning...";

    try {
        const res = await fetch("/api/scan");
        if (!res.ok) throw new Error(`Scan failed: ${res.status}`);

        latestScan = await res.json();
        scanHistory.unshift({ time: new Date().toLocaleString(), data: latestScan });

        renderEnvironment(latestScan.environment);
        renderTopSummary(latestScan);
        renderBasic();

        scanBtn.textContent = "Scan Again";
    } catch (err) {
        contentArea.innerHTML = `<pre>${esc(err.message)}</pre>`;
        alert("Scan failed. Check server.log.");
        scanBtn.textContent = "New Scan";
    } finally {
        scanBtn.disabled = false;
    }
}

async function loadEnvironment() {
    try {
        const res = await fetch("/api/environment");
        const env = await res.json();
        renderEnvironment(env);
    } catch {
        environmentBanner.textContent = "Environment check failed.";
    }
}

document.querySelectorAll(".nav-item").forEach(btn => {
    btn.addEventListener("click", () => {
        const page = btn.dataset.page;

        if (page === "dashboard") return renderDashboard();
        if (page === "history") return renderHistory();
        if (page === "basic") return renderBasic();
        if (page === "hardware") return renderHardware();
        if (page === "board") return renderBoard();
        if (page === "gpu") return renderGpu();
        if (page === "network") return renderNetwork();
        if (page === "peripherals") return renderPeripherals();
        if (page === "health") return renderHealth();
        if (page === "cooling") return renderCooling();
        if (page === "performance") return renderPerformance();
        if (page === "upgrade") return renderUpgrade();
        if (page === "skills") return renderSkills();
        if (page === "reports") return renderReports();
        if (page === "keyboard") return renderKeyboard();
        if (page === "displaytest") return renderDisplayTest();
        if (page === "settings") return renderSettings();
    });
});

scanBtn.addEventListener("click", runScan);
loadEnvironment();
renderDashboard();
''')

# -----------------------------
# Append CSS upgrades
# -----------------------------
css_path = Path("static/css/style.css")
css = css_path.read_text() if css_path.exists() else ""

extra_css = r'''

.info-banner {
    padding: 16px 18px;
    border-radius: 16px;
    background: rgba(59, 130, 246, 0.10);
    border: 1px solid rgba(59, 130, 246, 0.25);
    color: #bfdbfe;
    margin-bottom: 18px;
}

.info-row {
    grid-template-columns: 190px 1fr 110px;
}

.confidence {
    color: #ef4444;
    background: rgba(239, 68, 68, 0.12);
    padding: 4px 8px;
    border-radius: 7px;
    font-size: 11px;
    font-weight: 900;
    width: fit-content;
}

.card-note,
.muted {
    color: var(--muted);
    line-height: 1.6;
}

.pill {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 999px;
    font-weight: 900;
    font-size: 12px;
    text-transform: uppercase;
}

.pill.pass {
    background: rgba(16, 185, 129, 0.16);
    color: #10b981;
}

.pill.fail {
    background: rgba(239, 68, 68, 0.16);
    color: #f87171;
}

.pill.warn {
    background: rgba(245, 158, 11, 0.16);
    color: #fbbf24;
}

.pill.neutral {
    background: rgba(59, 130, 246, 0.18);
    color: #93c5fd;
}

.health-score-card,
.keyboard-panel,
.skill-selector,
.compat-card,
.display-card,
.gpu-hero {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 22px;
    padding: 26px;
    margin-bottom: 22px;
    box-shadow: var(--shadow);
}

.health-score-card h1 {
    font-size: 56px;
    margin: 10px 0;
}

.keyboard-header,
.compat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.keyboard-progress {
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.18);
    margin: 20px 0;
    overflow: hidden;
}

.keyboard-progress span {
    display: block;
    height: 100%;
    background: #10b981;
}

.keyboard-grid {
    display: grid;
    grid-template-columns: repeat(14, minmax(44px, 1fr));
    gap: 8px;
}

.key {
    background: #162235;
    color: #cbd5e1;
    border: 1px solid #2a3a52;
    border-radius: 9px;
    padding: 13px 8px;
    font-weight: 800;
    cursor: pointer;
}

.key.tested {
    background: rgba(16, 185, 129, 0.25);
    color: #bbf7d0;
    border-color: rgba(16, 185, 129, 0.65);
}

.warning-box {
    margin: 20px 0;
    padding: 20px;
    border-radius: 16px;
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(245, 158, 11, 0.35);
    color: #fed7aa;
}

.success-box {
    margin: 20px 0;
    padding: 20px;
    border-radius: 16px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #bbf7d0;
}

.display-test-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-top: 14px;
}

.display-box {
    height: 170px;
    border-radius: 9px;
    display: grid;
    place-items: center;
    font-weight: 900;
    border: 1px solid var(--border);
    cursor: pointer;
    text-transform: uppercase;
    letter-spacing: 0.2em;
}

.display-box.white { background: white; color: black; }
.display-box.black { background: black; color: white; }
.display-box.red { background: #dc2626; color: white; }
.display-box.green { background: #16a34a; color: white; }
.display-box.blue { background: #2563eb; color: white; }
.display-box.cyan { background: #0891b2; color: white; }
.display-box.gradient { background: linear-gradient(90deg, black, white); color: #999; }
.display-box.gray { background: #6b7280; color: white; }
.display-box.backlight { background: #050505; color: #333; }

.fullscreen-test {
    position: fixed;
    inset: 0;
    z-index: 99999;
    display: grid;
    place-items: center;
    font-weight: 900;
    color: rgba(255,255,255,0.6);
}

.skill-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 20px;
}

.skill-btn {
    padding: 16px;
    border-radius: 12px;
    background: #162235;
    border: 1px solid #2a3a52;
    color: #cbd5e1;
    font-weight: 900;
    cursor: pointer;
}

.skill-btn.active,
.skill-btn:hover {
    color: #3b82f6;
    border-color: #2563eb;
    background: rgba(37, 99, 235, 0.16);
}

.compat-table {
    margin-top: 20px;
}

.compat-row {
    display: grid;
    grid-template-columns: 1fr 1.3fr 1.3fr 1fr 1fr;
    gap: 18px;
    padding: 16px 0;
    border-top: 1px solid rgba(148, 163, 184, 0.16);
    align-items: center;
}

.compat-row.header {
    color: #64748b;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 12px;
}

.print-report {
    background: #ffffff;
    color: #0f172a;
    border-radius: 24px;
    padding: 30px;
}

.print-report .info-card {
    background: #ffffff;
    color: #0f172a;
    box-shadow: none;
    border: 1px solid #e2e8f0;
}

.print-report .info-value,
.print-report .info-key {
    color: #0f172a;
}

.report-header {
    display: flex;
    justify-content: space-between;
    border-bottom: 2px solid #e5e7eb;
    padding-bottom: 18px;
    margin-bottom: 24px;
}

.report-logo {
    display: flex;
    gap: 14px;
    align-items: center;
}

.report-logo-mark {
    width: 56px;
    height: 56px;
    border-radius: 16px;
    background: linear-gradient(135deg, #22d3ee, #3b82f6);
    display: grid;
    place-items: center;
    color: white;
    font-weight: 900;
}

.report-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
}

.report-actions {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 20px;
}

.small-btn {
    padding: 11px 15px;
    font-size: 13px;
}

@media print {
    .sidebar,
    .topbar,
    .environment-banner,
    .hero-grid,
    .report-actions {
        display: none !important;
    }

    body {
        background: white !important;
    }

    .main-content {
        padding: 0 !important;
    }
}

@media (max-width: 1100px) {
    .info-row {
        grid-template-columns: 1fr;
    }

    .keyboard-grid {
        grid-template-columns: repeat(4, 1fr);
    }

    .skill-grid,
    .display-test-grid,
    .report-grid {
        grid-template-columns: 1fr;
    }

    .compat-row {
        grid-template-columns: 1fr;
    }
}
'''

css_path.write_text(css + extra_css)

print("Enterprise pages and live-data sections added successfully.")
print("Run: python3 -m py_compile app.py collectors/*.py")
print("Then restart Flask.")