from pathlib import Path

# -------------------------
# Replace index.html
# -------------------------
Path("templates/index.html").write_text(r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>SystemLens | Hardware Intelligence</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="/static/css/style.css?v=500">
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
                <p>LEVEL 1 — BASIC</p>
                <button class="nav-item active" data-page="basic">Basic Specs</button>
            </div>

            <div class="side-group">
                <p>LEVEL 2 — HARDWARE</p>
                <button class="nav-item" data-page="deep">Detailed Specs</button>
                <button class="nav-item" data-page="board">Motherboard & BIOS</button>
                <button class="nav-item" data-page="gpu">GPU & Display</button>
            </div>

            <div class="side-group">
                <p>LEVEL 3 — HEALTH</p>
                <button class="nav-item" data-page="health">Health Specs</button>
                <button class="nav-item" data-page="keyboard">Keyboard Test</button>
                <button class="nav-item" data-page="displaytest">Display Test</button>
            </div>

            <div class="side-group">
                <p>INTELLIGENCE</p>
                <button class="nav-item" data-page="skills">Skill Suitability</button>
                <button class="nav-item" data-page="reports">Reports</button>
            </div>

            <div class="sidebar-note">
                <strong>No Fake Specs</strong>
                <span>Unavailable values are shown as Not Available.</span>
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
                    <p>Click New Scan to unlock Basic, Detailed, Health, Keyboard Test, Display Test, Skill Suitability, and Reports.</p>
                </div>
            </section>
        </main>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
    <script src="/static/js/app.js?v=500"></script>
</body>
</html>
''')

# -------------------------
# Replace app.js
# -------------------------
Path("static/js/app.js").write_text(r'''let latestScan = null;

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
    "UI/UX Design": { cpu: 4, ram: 8, storage: 50, gpu: false },
    "Graphic Design": { cpu: 6, ram: 16, storage: 80, gpu: true },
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

function short(x, n = 500) {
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

function row(k, val) {
    return `
        <div class="info-row">
            <span class="info-key">${esc(k)}</span>
            <span class="info-value">${esc(val)}</span>
        </div>
    `;
}

function card(title, rows) {
    return `
        <div class="info-card">
            <h3>${title}</h3>
            <div class="info-table">${rows}</div>
        </div>
    `;
}

function pill(text, type = "neutral") {
    return `<span class="pill ${type}">${text}</span>`;
}

function objRows(obj) {
    return Object.entries(obj || {})
        .map(([k, val]) => row(k, typeof val === "object" ? JSON.stringify(val, null, 2) : val))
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

function renderBasic() {
    if (!needScan()) return;
    setActive("basic");
    setTitle("Level 1 — Basic Specs", "Clean summary of major hardware components.");

    const d = latestScan;

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("CPU", 
                row("Processor", d.cpu?.cpu_brand || d.cpu?.processor_name) +
                row("Physical Cores", d.cpu?.physical_cores) +
                row("Logical Threads", d.cpu?.logical_threads) +
                row("Current Usage", `${v(d.cpu?.current_usage_percent)}%`)
            )}

            ${card("RAM",
                row("Total RAM", `${v(d.ram?.total_ram_gb)} GB`) +
                row("Available RAM", `${v(d.ram?.available_ram_gb)} GB`) +
                row("Used RAM", `${v(d.ram?.used_ram_gb)} GB`) +
                row("Usage", `${v(d.ram?.ram_usage_percent)}%`)
            )}

            ${card("SSD / Storage",
                row("Total Storage", `${v(d.storage?.summary?.total_storage_gb)} GB`) +
                row("Used Storage", `${v(d.storage?.summary?.used_storage_gb)} GB`) +
                row("Free Storage", `${v(d.storage?.summary?.free_storage_gb)} GB`) +
                row("Partitions", d.storage?.summary?.partition_count)
            )}

            ${card("Battery",
                row("Battery Present", d.battery?.battery_present) +
                row("Charge", `${v(d.battery?.charge_percent)}%`) +
                row("Plugged", d.battery?.power_plugged) +
                row("Cycle Count", d.battery?.cycle_count) +
                row("Condition", d.battery?.condition)
            )}

            ${card("GPU",
                row("GPU Available", d.gpu?.gpu_detected) +
                row("GPU Specs", short(d.gpu?.graphics_details, 350))
            )}

            ${card("LCD / LED Display",
                row("Display Detected", d.display?.display_detected) +
                row("Panel Type", d.display?.panel_type) +
                row("Display Specs", short(d.display?.display_details, 350))
            )}
        </div>
    `;
}

function renderDeep() {
    if (!needScan()) return;
    setActive("deep");
    setTitle("Level 2 — Detailed Specs", "Deep OS-level and manufacturer-level details.");

    const d = latestScan;

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("System Evidence", objRows(d.system))}
            ${card("CPU + Cache",
                row("Processor", d.cpu?.cpu_brand || d.cpu?.processor_name) +
                row("L1 Cache", d.cpu?.cpu_l1_cache) +
                row("L2 Cache", d.cpu?.cpu_l2_cache) +
                row("L3 Cache", d.cpu?.cpu_l3_cache) +
                row("Frequency", d.cpu?.current_frequency_mhz)
            )}
            ${card("RAM Deep Details",
                row("Memory Profiler", short(d.ram?.memory_from_system_profiler || d.ram?.memory_modules, 900)) +
                row("Memory Pressure", short(d.ram?.memory_pressure, 500))
            )}
            ${card("Storage Deep Details",
                row("Physical Overview", short(d.storage?.physical_storage_overview || d.storage?.lsblk, 900)) +
                row("NVMe / SATA", short(d.storage?.nvme_sata_details, 900)) +
                row("SMART", d.storage?.smart_note || d.storage?.smart_status)
            )}
        </div>
    `;
}

function renderBoard() {
    if (!needScan()) return;
    setActive("board");
    setTitle("Motherboard & BIOS", "Board, BIOS, firmware, serial, and limitation details.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("Motherboard / BIOS", objRows(latestScan.motherboard))}
        </div>
    `;
}

function renderGpuDisplay() {
    if (!needScan()) return;
    setActive("gpu");
    setTitle("GPU & Display", "Graphics processor and LCD/LED display evidence.");

    contentArea.innerHTML = `
        <div class="card-grid">
            ${card("GPU Analysis", objRows(latestScan.gpu))}
            ${card("LCD / LED Display", objRows(latestScan.display))}
        </div>
    `;
}

function healthScore() {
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
    setTitle("Level 3 — Health Specs", "RAM, storage, battery, keyboard and display health indicators.");

    const h = healthScore();
    const d = latestScan;

    contentArea.innerHTML = `
        <div class="health-score-card">
            <span class="label">Overall Health</span>
            <h1>${h.score}/100</h1>
            ${pill(h.status, h.score >= 80 ? "pass" : h.score >= 60 ? "warn" : "fail")}
            <p>This is a software-based estimate. Physical condition needs manual inspection.</p>
        </div>

        <div class="card-grid">
            ${card("RAM Health",
                row("Usage", `${h.ram}%`) +
                row("Status", h.ram > 85 ? "High Usage" : "Normal")
            )}

            ${card("Storage Health",
                row("Usage", `${h.storage}%`) +
                row("Status", h.storage > 90 ? "Low Space" : "Normal")
            )}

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
    setTitle("Keyboard Test", "Press keys or click keys manually. Green means tested.");

    const tested = new Set(keyboardState.tested_keys);

    contentArea.innerHTML = `
        <div class="keyboard-panel">
            <div class="keyboard-header">
                <h3>Interactive Key Tester</h3>
                <div>
                    ${pill(`${keyboardState.key_count} Tested`, "pass")}
                    ${pill(`${REQUIRED_KEYS.length - keyboardState.key_count} Remaining`, "neutral")}
                </div>
            </div>

            <div class="keyboard-grid">
                ${REQUIRED_KEYS.map(k => `
                    <button class="key ${tested.has(k) ? "tested" : ""}" data-key="${esc(k)}">
                        ${k === " " ? "Space" : esc(k)}
                    </button>
                `).join("")}
            </div>

            <div class="warning-box">
                <strong>Physical Condition Cannot Be Confirmed</strong>
                <p>Software verifies key response only. Keyboard originality, water damage, and physical wear require manual inspection.</p>
            </div>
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
    setTitle("Display Test", "Manual LCD/LED color and defect inspection.");

    contentArea.innerHTML = `
        <div class="display-test-grid">
            <div class="display-box white">White</div>
            <div class="display-box black">Black</div>
            <div class="display-box red">Red</div>
            <div class="display-box green">Green</div>
            <div class="display-box blue">Blue</div>
        </div>

        <div class="warning-box">
            <strong>Manual Display Inspection Required</strong>
            <p>Check dead pixels, lines, flicker, pressure marks, backlight bleeding, and uneven brightness.</p>
        </div>
    `;
}

function evaluateSkill(name) {
    const req = SKILLS[name];
    const d = latestScan;

    const cpu = Number(d.cpu?.logical_threads || d.cpu?.physical_cores || 0);
    const ram = Number(d.ram?.total_ram_gb || 0);
    const free = Number(d.storage?.summary?.free_storage_gb || 0);
    const gpu = String(d.gpu?.gpu_detected || "").toLowerCase().includes("yes");

    const checks = [
        ["CPU", `${req.cpu}+ practical threads/cores`, cpu, cpu >= req.cpu],
        ["RAM", `${req.ram} GB minimum`, `${ram} GB`, ram >= req.ram],
        ["Storage", `${req.storage} GB free minimum`, `${free} GB free`, free >= req.storage],
        ["GPU", req.gpu ? "GPU required/recommended" : "Not required", gpu ? "Detected" : "Not detected", req.gpu ? gpu : true]
    ];

    return checks;
}

function renderSkills(selected = "Web Development") {
    if (!needScan()) return;
    setActive("skills");
    setTitle("Skill Suitability", "Check whether this system is suitable for professional use cases.");

    const checks = evaluateSkill(selected);
    const passCount = checks.filter(x => x[3]).length;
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
                    ${pill(full ? "Fully Compatible" : "Needs Upgrade", full ? "pass" : "warn")}
                    ${pill(`${passCount} Pass`, "neutral")}
                </div>
            </div>

            <div class="compat-table">
                <div class="compat-row header">
                    <span>Requirement</span>
                    <span>Minimum Needed</span>
                    <span>Detected Hardware</span>
                    <span>Result</span>
                </div>

                ${checks.map(c => `
                    <div class="compat-row">
                        <span>${c[0]}</span>
                        <span>${c[1]}</span>
                        <span>${c[2]}</span>
                        <span>${c[3] ? pill("Pass", "pass") : pill("Needs Upgrade", "fail")}</span>
                    </div>
                `).join("")}
            </div>
        </div>
    `;

    document.querySelectorAll(".skill-btn").forEach(btn => {
        btn.addEventListener("click", () => renderSkills(btn.dataset.skill));
    });
}

function buildReport() {
    const d = latestScan;
    const h = healthScore();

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

function downloadJson() {
    const data = {
        ...latestScan,
        keyboard_test: keyboardState,
        health: healthScore()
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

        if (page === "basic") return renderBasic();
        if (page === "deep") return renderDeep();
        if (page === "board") return renderBoard();
        if (page === "gpu") return renderGpuDisplay();
        if (page === "health") return renderHealth();
        if (page === "keyboard") return renderKeyboard();
        if (page === "displaytest") return renderDisplayTest();
        if (page === "skills") return renderSkills();
        if (page === "reports") return renderReports();
    });
});

scanBtn.addEventListener("click", runScan);
loadEnvironment();
''')

# -------------------------
# Append missing CSS
# -------------------------
css = Path("static/css/style.css")
text = css.read_text() if css.exists() else ""

extra_css = r'''

.side-group {
    margin: 24px 0;
}

.side-group p {
    color: rgba(148, 163, 184, 0.45);
    text-transform: uppercase;
    letter-spacing: 0.18em;
    font-size: 11px;
    font-weight: 900;
    margin: 0 0 10px;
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
.compat-card {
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

.keyboard-grid {
    display: grid;
    grid-template-columns: repeat(14, minmax(44px, 1fr));
    gap: 8px;
    margin-top: 24px;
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
    margin-top: 24px;
    padding: 20px;
    border-radius: 16px;
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(245, 158, 11, 0.35);
    color: #fed7aa;
}

.display-test-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
}

.display-box {
    height: 180px;
    border-radius: 18px;
    display: grid;
    place-items: center;
    font-weight: 900;
    border: 1px solid var(--border);
}

.display-box.white { background: white; color: black; }
.display-box.black { background: black; color: white; }
.display-box.red { background: red; color: white; }
.display-box.green { background: green; color: white; }
.display-box.blue { background: blue; color: white; }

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
    grid-template-columns: 1fr 1.3fr 1.3fr 1fr;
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

@media (max-width: 900px) {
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

if "keyboard-grid" not in text:
    css.write_text(text + extra_css)
else:
    css.write_text(text)

print("Pages repaired: Keyboard Test, Skill Suitability, Display Test, Health, Reports.")