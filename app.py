from flask import Flask, jsonify, render_template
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
            "Cloud demo mode: this deployment cannot scan the visitor's personal computer. "
            "Run SystemLens locally or use a local agent for real hardware scanning."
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
        "display": get_display_info()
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
