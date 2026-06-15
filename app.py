from flask import Flask, jsonify, render_template
import platform
import os
import traceback

from collectors.system import get_system_info
from collectors.cpu import get_cpu_info
from collectors.ram import get_ram_info
from collectors.storage import get_storage_info
from collectors.battery import get_battery_info
from collectors.motherboard import get_motherboard_info
from collectors.gpu import get_gpu_info
from collectors.display import get_display_info

try:
    from collectors.network import get_network_info
except Exception:
    get_network_info = None

try:
    from collectors.peripherals import get_peripherals_info
except Exception:
    get_peripherals_info = None

try:
    from collectors.cooling import get_cooling_info
except Exception:
    get_cooling_info = None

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
            "Cloud demo mode: this deployment cannot scan the visitor's personal computer. Run SystemLens locally or use a local agent for real hardware scanning."
            if is_cloud else
            "Local live scan mode: SystemLens is scanning this machine's accessible hardware."
        )
    }

def safe_collect(name, collector):
    try:
        if collector is None:
            raise RuntimeError("Collector not available")
        return collector()
    except Exception as e:
        return {
            "error": "Collector failed safely",
            "collector": name,
            "message": str(e),
            "source": "SystemLens safe collector wrapper",
            "confidence": "Restricted",
            "limitation": "This data is not available in the current runtime. On Vercel/serverless, hardware access is restricted. Run locally or use a local agent for real hardware scan."
        }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/environment")
def environment():
    return jsonify(detect_runtime())

@app.route("/api/scan")
def scan():
    return jsonify({
        "environment": detect_runtime(),
        "system": safe_collect("system", get_system_info),
        "cpu": safe_collect("cpu", get_cpu_info),
        "ram": safe_collect("ram", get_ram_info),
        "storage": safe_collect("storage", get_storage_info),
        "battery": safe_collect("battery", get_battery_info),
        "motherboard": safe_collect("motherboard", get_motherboard_info),
        "gpu": safe_collect("gpu", get_gpu_info),
        "display": safe_collect("display", get_display_info),
        "network": safe_collect("network", get_network_info),
        "peripherals": safe_collect("peripherals", get_peripherals_info),
        "cooling": safe_collect("cooling", get_cooling_info)
    })

@app.route("/api/debug")
def debug():
    return jsonify({
        "status": "ok",
        "environment": detect_runtime(),
        "python": platform.python_version(),
        "cwd": os.getcwd(),
        "files": os.listdir(".")
    })

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "app": "SystemLens",
        "mode": detect_runtime()["mode"]
    })

@app.errorhandler(Exception)
def handle_error(e):
    return jsonify({
        "status": "error",
        "message": str(e),
        "trace": traceback.format_exc()
    }), 500

if __name__ == "__main__":
    print("Starting SystemLens at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
