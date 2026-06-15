from flask import Flask, jsonify, render_template
import platform
import os
import traceback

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
            "Cloud Demo Mode: this web deployment cannot scan the visitor laptop. "
            "For accurate CPU, RAM, SSD, battery, keyboard, display and motherboard data, run SystemLens locally or use a future local agent."
            if is_cloud else
            "Local Live Scan Mode: SystemLens is scanning this machine's accessible hardware."
        )
    }


def restricted_payload(component):
    return {
        "status": "Restricted",
        "component": component,
        "source": "Cloud/serverless runtime",
        "confidence": "Restricted",
        "limitation": (
            "This value cannot be accurately detected from Vercel. "
            "Real hardware scanning requires local SystemLens app or local agent."
        )
    }


def safe_import_and_collect(module_name, function_name, component):
    try:
        module = __import__(module_name, fromlist=[function_name])
        func = getattr(module, function_name)
        result = func()
        if result is None:
            return restricted_payload(component)
        return result
    except Exception as e:
        payload = restricted_payload(component)
        payload["error"] = str(e)
        return payload


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/environment")
def environment():
    return jsonify(detect_runtime())


@app.route("/api/scan")
def scan():
    env = detect_runtime()

    return jsonify({
        "environment": env,
        "system": safe_import_and_collect("collectors.system", "get_system_info", "system"),
        "cpu": safe_import_and_collect("collectors.cpu", "get_cpu_info", "cpu"),
        "ram": safe_import_and_collect("collectors.ram", "get_ram_info", "ram"),
        "storage": safe_import_and_collect("collectors.storage", "get_storage_info", "storage"),
        "battery": safe_import_and_collect("collectors.battery", "get_battery_info", "battery"),
        "motherboard": safe_import_and_collect("collectors.motherboard", "get_motherboard_info", "motherboard"),
        "gpu": safe_import_and_collect("collectors.gpu", "get_gpu_info", "gpu"),
        "display": safe_import_and_collect("collectors.display", "get_display_info", "display"),
        "network": safe_import_and_collect("collectors.network", "get_network_info", "network"),
        "peripherals": safe_import_and_collect("collectors.peripherals", "get_peripherals_info", "peripherals"),
        "cooling": safe_import_and_collect("collectors.cooling", "get_cooling_info", "cooling")
    })


@app.route("/api/debug")
def debug():
    return jsonify({
        "status": "ok",
        "environment": detect_runtime(),
        "python": platform.python_version(),
        "cwd": os.getcwd(),
        "vercel": os.environ.get("VERCEL"),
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
        "trace": traceback.format_exc(),
        "note": "On Vercel, check Function Logs. There is no local server.log file."
    }), 500


if __name__ == "__main__":
    print("Starting SystemLens at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
