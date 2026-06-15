from pathlib import Path

# -----------------------------
# Add missing feature page script
# -----------------------------
Path("static/js/feature_pages_fix.js").write_text(r'''
let featureScan = null;
let featureKeyboard = {
    tested: false,
    tested_keys: [],
    key_count: 0,
    status: "Not Tested"
};

const FEATURE_KEYS = [
    "Escape","F1","F2","F3","F4","F5","F6","F7","F8","F9","F10","F11","F12",
    "`","1","2","3","4","5","6","7","8","9","0","-","=","Backspace",
    "Tab","q","w","e","r","t","y","u","i","o","p","[","]","\\",
    "CapsLock","a","s","d","f","g","h","j","k","l",";","'","Enter",
    "Shift","z","x","c","v","b","n","m",",",".","/",
    "Control","Meta","Alt"," ","ArrowLeft","ArrowUp","ArrowDown","ArrowRight"
];

const FEATURE_SKILLS = {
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

function fv(value) {
    if (value === null || value === undefined || value === "") return "Not Available";
    return value;
}

function fe(value) {
    return String(fv(value))
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;");
}

function fshort(value, limit = 600) {
    value = String(fv(value));
    return value.length > limit ? value.slice(0, limit) + "..." : value;
}

function fContent() {
    return document.getElementById("contentArea") || document.querySelector(".content-area") || document.querySelector("main");
}

function fTitle(title, subtitle) {
    const h = document.getElementById("pageTitle");
    const p = document.getElementById("pageSubtitle");
    if (h) h.textContent = title;
    if (p) p.textContent = subtitle;
}

function fPill(text, type = "neutral") {
    return `<span class="feature-pill ${type}">${fe(text)}</span>`;
}

function fRow(key, value, source = "~ Data") {
    return `
        <div class="feature-row">
            <span>${fe(key)}</span>
            <strong>${fe(value)}</strong>
            <em>${fe(source)}</em>
        </div>
    `;
}

function fCard(title, rows) {
    return `
        <div class="feature-card">
            <h3>${fe(title)}</h3>
            <div>${rows}</div>
        </div>
    `;
}

function setFeatureActive(name) {
    document.querySelectorAll(".nav-item").forEach(btn => {
        const text = btn.textContent.trim().toLowerCase();
        btn.classList.toggle("active", text === name.toLowerCase());
    });
}

async function getFeatureScan() {
    if (featureScan) return featureScan;

    const area = fContent();
    if (area) {
        area.innerHTML = `
            <div class="feature-card">
                <h3>Scanning...</h3>
                <p class="feature-muted">Collecting live system data. Please wait.</p>
            </div>
        `;
    }

    const response = await fetch("/api/scan");
    if (!response.ok) throw new Error("Scan failed: " + response.status);

    featureScan = await response.json();
    return featureScan;
}

function addMissingButtons() {
    const sidebar = document.querySelector(".sidebar");
    if (!sidebar) return;

    const text = sidebar.textContent;

    if (!text.includes("Skill Suitability") || !text.includes("Keyboard Test") || !text.includes("Display Test")) {
        const block = document.createElement("div");
        block.className = "side-group feature-added-group";
        block.innerHTML = `
            <p>Feature Pages</p>
            <button class="nav-item" data-force-page="skills">Skill Suitability</button>
            <button class="nav-item" data-force-page="keyboard">Keyboard Test</button>
            <button class="nav-item" data-force-page="display">Display Test</button>
            <button class="nav-item" data-force-page="reports">Reports</button>
        `;

        const note = sidebar.querySelector(".sidebar-note");
        if (note) {
            sidebar.insertBefore(block, note);
        } else {
            sidebar.appendChild(block);
        }
    }
}

function renderForcedKeyboard() {
    setFeatureActive("Keyboard Test");
    fTitle("Keyboard Test", "Interactive key response test — press keys or click to mark tested.");

    const area = fContent();
    const tested = new Set(featureKeyboard.tested_keys);
    const percent = Math.round((featureKeyboard.key_count / FEATURE_KEYS.length) * 100);

    area.innerHTML = `
        <div class="feature-keyboard-panel">
            <div class="feature-page-head">
                <div>
                    <h3>Interactive Key Tester</h3>
                    <p>Click keys or type on your keyboard. Green means tested.</p>
                </div>
                <div>
                    ${fPill(featureKeyboard.key_count + " Tested", "pass")}
                    ${fPill((FEATURE_KEYS.length - featureKeyboard.key_count) + " Remaining", "neutral")}
                    ${fPill(percent + "%", "neutral")}
                </div>
            </div>

            <div class="feature-progress">
                <span style="width:${percent}%"></span>
            </div>

            <div class="feature-key-grid">
                ${FEATURE_KEYS.map(k => `
                    <button class="feature-key ${tested.has(k) ? "tested" : ""}" data-key="${fe(k)}">
                        ${k === " " ? "Space" : fe(k)}
                    </button>
                `).join("")}
            </div>
        </div>

        <div class="feature-warning">
            <strong>Physical Condition Cannot Be Confirmed</strong>
            <p>Software verifies key response only. Keyboard originality, water damage, physical wear, and intermittent faults require manual inspection.</p>
        </div>
    `;

    document.querySelectorAll(".feature-key").forEach(btn => {
        btn.addEventListener("click", () => markForcedKey(btn.dataset.key));
    });
}

function markForcedKey(key) {
    if (!featureKeyboard.tested_keys.includes(key)) {
        featureKeyboard.tested_keys.push(key);
    }

    featureKeyboard.tested = featureKeyboard.tested_keys.length > 0;
    featureKeyboard.key_count = featureKeyboard.tested_keys.length;
    featureKeyboard.status = "Keyboard Response Working";

    renderForcedKeyboard();
}

window.addEventListener("keydown", (e) => {
    const active = document.querySelector(".nav-item.active");
    if (!active) return;

    if (active.textContent.trim().toLowerCase() === "keyboard test") {
        e.preventDefault();
        markForcedKey(e.key);
    }
});

async function renderForcedDisplay() {
    setFeatureActive("Display Test");
    fTitle("Display Test", "Visual inspection tools — dead pixels, burn-in, backlight uniformity, and color accuracy.");

    let data = null;
    try {
        data = await getFeatureScan();
    } catch {
        data = {};
    }

    const area = fContent();
    area.innerHTML = `
        <div class="feature-card">
            <h3>Test Patterns — Click to Fullscreen</h3>
            <div class="feature-display-grid">
                <button class="feature-display white" data-bg="#ffffff">White</button>
                <button class="feature-display black" data-bg="#000000">Black</button>
                <button class="feature-display red" data-bg="#dc2626">Red</button>
                <button class="feature-display green" data-bg="#16a34a">Green</button>
                <button class="feature-display blue" data-bg="#2563eb">Blue</button>
                <button class="feature-display cyan" data-bg="#0891b2">Cyan</button>
                <button class="feature-display gray" data-bg="#6b7280">Gray</button>
                <button class="feature-display gradient" data-bg="gradient">Gradient</button>
                <button class="feature-display black" data-bg="#000000">Dead Pixel</button>
                <button class="feature-display backlight" data-bg="#050505">Backlight</button>
            </div>
        </div>

        ${fCard("Detected Display Data",
            fRow("Display Detected", data.display?.display_detected) +
            fRow("Panel Type", data.display?.panel_type, "~ Estimated") +
            fRow("Display Details", fshort(data.display?.display_details, 900))
        )}

        <div class="feature-warning">
            <strong>Manual Visual Inspection Required</strong>
            <p>Check for dead pixels, lines, flickering, pressure marks, backlight bleeding, uneven brightness, and color patches.</p>
        </div>
    `;

    document.querySelectorAll(".feature-display").forEach(btn => {
        btn.addEventListener("click", () => {
            const overlay = document.createElement("div");
            overlay.className = "feature-fullscreen-test";
            overlay.innerHTML = `<span>Click to exit</span>`;

            if (btn.dataset.bg === "gradient") {
                overlay.style.background = "linear-gradient(90deg, #000, #fff)";
            } else {
                overlay.style.background = btn.dataset.bg;
            }

            document.body.appendChild(overlay);
            overlay.addEventListener("click", () => overlay.remove());
        });
    });
}

function evaluateFeatureSkill(data, skillName) {
    const req = FEATURE_SKILLS[skillName];

    const cpu = Number(data.cpu?.logical_threads || data.cpu?.physical_cores || 0);
    const ram = Number(data.ram?.total_ram_gb || 0);
    const storage = Number(data.storage?.summary?.free_storage_gb || 0);
    const gpuDetected = String(data.gpu?.gpu_detected || "").toLowerCase().includes("yes");
    const displayDetected = String(data.display?.display_detected || "").toLowerCase().includes("yes");

    return [
        ["CPU", `${req.cpu}+ practical threads/cores`, cpu || "Not Available", "Live CPU", cpu >= req.cpu],
        ["RAM", `${req.ram} GB minimum`, `${ram} GB`, "Live RAM", ram >= req.ram],
        ["Storage", `${req.storage} GB free minimum`, `${storage} GB free`, "Live Storage", storage >= req.storage],
        ["Display", "Display detected", displayDetected ? "Detected" : "Not Available", "Display Scan", displayDetected],
        ["GPU", req.gpu ? "GPU recommended/required" : "Not required", gpuDetected ? "Detected" : "Not Detected", "GPU Scan", req.gpu ? gpuDetected : true]
    ];
}

async function renderForcedSkills(selected = "Web Development") {
    setFeatureActive("Skill Suitability");
    fTitle("Skill Suitability Check", "Compare hardware against minimum requirements for 13 professional use cases.");

    const data = await getFeatureScan();
    const checks = evaluateFeatureSkill(data, selected);
    const passCount = checks.filter(c => c[4]).length;
    const full = passCount === checks.length;

    const area = fContent();

    area.innerHTML = `
        <div class="feature-card">
            <h3>Select Use Case</h3>
            <div class="feature-skill-grid">
                ${Object.keys(FEATURE_SKILLS).map(name => `
                    <button class="feature-skill-btn ${name === selected ? "active" : ""}" data-skill="${fe(name)}">
                        ${fe(name)}
                    </button>
                `).join("")}
            </div>
        </div>

        <div class="feature-card">
            <div class="feature-page-head">
                <h3>${fe(selected)} — Compatibility Report</h3>
                <div>
                    ${fPill(full ? "Fully Compatible" : "Partial / Needs Upgrade", full ? "pass" : "warn")}
                    ${fPill(passCount + " Pass", "neutral")}
                </div>
            </div>

            <div class="feature-compat-table">
                <div class="feature-compat-row header">
                    <span>Requirement</span>
                    <span>Minimum Needed</span>
                    <span>Detected Hardware</span>
                    <span>Data Source</span>
                    <span>Result</span>
                </div>

                ${checks.map(c => `
                    <div class="feature-compat-row">
                        <span>${fe(c[0])}</span>
                        <span>${fe(c[1])}</span>
                        <span>${fe(c[2])}</span>
                        <span>${fe(c[3])}</span>
                        <span>${c[4] ? fPill("✓ Pass", "pass") : fPill("Needs Upgrade", "fail")}</span>
                    </div>
                `).join("")}
            </div>
        </div>

        <div class="${full ? "feature-success" : "feature-warning"}">
            <strong>${full ? "Fully Compatible" : "Upgrade Recommended"}</strong>
            <p>${full ? `All minimum requirements for ${selected} are met.` : `Some requirements for ${selected} need attention.`}</p>
        </div>

        <div class="feature-info">
            About Skill Checks: These checks use live detected values. Missing values are not guessed.
        </div>
    `;

    document.querySelectorAll(".feature-skill-btn").forEach(btn => {
        btn.addEventListener("click", () => renderForcedSkills(btn.dataset.skill));
    });
}

function featureHealth(data) {
    const ram = Number(data.ram?.ram_usage_percent || 0);
    const total = Number(data.storage?.summary?.total_storage_gb || 0);
    const used = Number(data.storage?.summary?.used_storage_gb || 0);
    const storage = total > 0 ? Math.round((used / total) * 100) : 0;

    let score = 100;
    if (ram > 85) score -= 20;
    else if (ram > 70) score -= 10;

    if (storage > 90) score -= 25;
    else if (storage > 80) score -= 12;

    let status = "Good";
    if (score < 60) status = "Needs Attention";
    else if (score < 80) status = "Fair";

    return { score, status, ram, storage };
}

function buildFeatureReport(data) {
    const h = featureHealth(data);

    return `
        <div id="featurePrintReport" class="feature-print-report">
            <div class="feature-report-header">
                <div class="feature-logo">
                    <div class="feature-logo-mark">SL</div>
                    <div>
                        <h2>SystemLens</h2>
                        <p>Professional Hardware Intelligence Report</p>
                    </div>
                </div>
                <div>
                    Generated: ${new Date().toLocaleString()}<br>
                    Mode: ${fe(data.environment?.mode)}
                </div>
            </div>

            <h1>Hardware Inspection Report</h1>
            <p>Basic specs, detailed specs, health specs, keyboard test, display test, and skill suitability summary.</p>

            <div class="feature-report-grid">
                ${fCard("CPU & Cache",
                    fRow("Processor", data.cpu?.cpu_brand || data.cpu?.processor_name) +
                    fRow("Physical Cores", data.cpu?.physical_cores) +
                    fRow("Threads", data.cpu?.logical_threads) +
                    fRow("L1 Cache", data.cpu?.cpu_l1_cache) +
                    fRow("L2 Cache", data.cpu?.cpu_l2_cache) +
                    fRow("L3 Cache", data.cpu?.cpu_l3_cache)
                )}

                ${fCard("RAM",
                    fRow("Total", `${fv(data.ram?.total_ram_gb)} GB`) +
                    fRow("Available", `${fv(data.ram?.available_ram_gb)} GB`) +
                    fRow("Usage", `${fv(data.ram?.ram_usage_percent)}%`)
                )}

                ${fCard("SSD / Storage",
                    fRow("Total", `${fv(data.storage?.summary?.total_storage_gb)} GB`) +
                    fRow("Used", `${fv(data.storage?.summary?.used_storage_gb)} GB`) +
                    fRow("Free", `${fv(data.storage?.summary?.free_storage_gb)} GB`)
                )}

                ${fCard("GPU",
                    fRow("Available", data.gpu?.gpu_detected) +
                    fRow("Specs", fshort(data.gpu?.graphics_details, 450))
                )}

                ${fCard("LCD / LED",
                    fRow("Detected", data.display?.display_detected) +
                    fRow("Panel Type", data.display?.panel_type) +
                    fRow("Details", fshort(data.display?.display_details, 450))
                )}

                ${fCard("Battery",
                    fRow("Present", data.battery?.battery_present) +
                    fRow("Charge", `${fv(data.battery?.charge_percent)}%`) +
                    fRow("Cycle Count", data.battery?.cycle_count) +
                    fRow("Condition", data.battery?.condition)
                )}

                ${fCard("Board / BIOS",
                    fRow("Model", data.motherboard?.hardware_model || data.motherboard?.board_name) +
                    fRow("Board ID", data.motherboard?.board_id) +
                    fRow("Firmware", data.motherboard?.firmware_version)
                )}

                ${fCard("Health + Keyboard",
                    fRow("Health Score", `${h.score}/100`) +
                    fRow("Health Status", h.status) +
                    fRow("Keyboard Tested", featureKeyboard.tested ? "Yes" : "No") +
                    fRow("Keys Tested", featureKeyboard.key_count) +
                    fRow("Keyboard Status", featureKeyboard.status)
                )}
            </div>
        </div>
    `;
}

async function renderForcedReports() {
    setFeatureActive("Reports");
    fTitle("Reports", "Export professional report as JSON, PDF, PNG, or print.");

    const data = await getFeatureScan();
    const area = fContent();

    area.innerHTML = `
        <div class="feature-report-actions">
            <button id="featureJsonBtn" class="primary-btn small-btn">Download JSON</button>
            <button id="featurePdfBtn" class="primary-btn small-btn">Download PDF</button>
            <button id="featurePngBtn" class="primary-btn small-btn">Download PNG</button>
            <button onclick="window.print()" class="primary-btn small-btn">Print</button>
        </div>

        ${buildFeatureReport(data)}
    `;

    document.getElementById("featureJsonBtn").addEventListener("click", () => downloadFeatureJson(data));
    document.getElementById("featurePdfBtn").addEventListener("click", downloadFeaturePdf);
    document.getElementById("featurePngBtn").addEventListener("click", downloadFeaturePng);
}

function downloadFeatureJson(data) {
    const finalData = {
        ...data,
        keyboard_test: featureKeyboard,
        health: featureHealth(data)
    };

    const blob = new Blob([JSON.stringify(finalData, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `systemlens-report-${Date.now()}.json`;
    a.click();
}

async function downloadFeaturePng() {
    const report = document.getElementById("featurePrintReport");
    const canvas = await html2canvas(report, { backgroundColor: "#ffffff", scale: 2 });
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = `systemlens-report-${Date.now()}.png`;
    a.click();
}

async function downloadFeaturePdf() {
    const report = document.getElementById("featurePrintReport");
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

document.addEventListener("click", async (event) => {
    const button = event.target.closest(".nav-item");
    if (!button) return;

    const label = button.textContent.trim().toLowerCase();
    const page = button.dataset.page || button.dataset.forcePage || "";

    try {
        if (label.includes("keyboard") || page === "keyboard") {
            event.preventDefault();
            renderForcedKeyboard();
        }

        if (label.includes("display test") || page === "display" || page === "displaytest") {
            event.preventDefault();
            await renderForcedDisplay();
        }

        if (label.includes("skill") || page === "skills") {
            event.preventDefault();
            await renderForcedSkills();
        }

        if (label.includes("reports") || page === "reports") {
            event.preventDefault();
            await renderForcedReports();
        }
    } catch (error) {
        const area = fContent();
        if (area) {
            area.innerHTML = `<pre>${fe(error.message)}</pre>`;
        }
        alert("Feature page failed. Check server.log or browser console.");
    }
});

addMissingButtons();
console.log("SystemLens feature pages patch loaded.");
''')

# -----------------------------
# Add script to index.html
# -----------------------------
index_path = Path("templates/index.html")
index = index_path.read_text()

if "feature_pages_fix.js" not in index:
    index = index.replace(
        '<script src="/static/js/app.js',
        '<script src="/static/js/feature_pages_fix.js?v=1200"></script>\n    <script src="/static/js/app.js'
    )

# Force cache version
index = index.replace("style.css?v=900", "style.css?v=1200")
index = index.replace("app.js?v=900", "app.js?v=1200")
index_path.write_text(index)

# -----------------------------
# Add CSS
# -----------------------------
css_path = Path("static/css/style.css")
css = css_path.read_text() if css_path.exists() else ""

extra_css = r'''

.feature-card,
.feature-keyboard-panel,
.feature-warning,
.feature-success,
.feature-info {
    background: var(--panel, #101827);
    border: 1px solid var(--border, rgba(148,163,184,0.18));
    border-radius: 22px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow, 0 24px 80px rgba(0,0,0,0.35));
}

.feature-card h3,
.feature-keyboard-panel h3 {
    margin: 0 0 16px;
}

.feature-page-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
}

.feature-muted {
    color: var(--muted, #9fb0c7);
}

.feature-row {
    display: grid;
    grid-template-columns: 210px 1fr 110px;
    gap: 14px;
    padding: 12px 0;
    border-top: 1px solid rgba(148,163,184,0.16);
}

.feature-row span {
    color: var(--muted, #9fb0c7);
}

.feature-row strong {
    color: var(--text, #f8fafc);
    white-space: pre-wrap;
    word-break: break-word;
}

.feature-row em {
    font-style: normal;
    color: #ef4444;
    background: rgba(239,68,68,0.12);
    border-radius: 7px;
    padding: 4px 8px;
    width: fit-content;
    height: fit-content;
    font-size: 11px;
    font-weight: 900;
}

.feature-pill {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 999px;
    font-weight: 900;
    font-size: 12px;
    text-transform: uppercase;
    margin-left: 6px;
}

.feature-pill.pass {
    background: rgba(16,185,129,0.16);
    color: #10b981;
}

.feature-pill.fail {
    background: rgba(239,68,68,0.16);
    color: #f87171;
}

.feature-pill.warn {
    background: rgba(245,158,11,0.16);
    color: #fbbf24;
}

.feature-pill.neutral {
    background: rgba(59,130,246,0.18);
    color: #93c5fd;
}

.feature-progress {
    height: 8px;
    border-radius: 999px;
    background: rgba(148,163,184,0.18);
    margin: 20px 0;
    overflow: hidden;
}

.feature-progress span {
    display: block;
    height: 100%;
    background: #10b981;
}

.feature-key-grid {
    display: grid;
    grid-template-columns: repeat(14, minmax(44px, 1fr));
    gap: 8px;
}

.feature-key {
    background: #162235;
    color: #cbd5e1;
    border: 1px solid #2a3a52;
    border-radius: 9px;
    padding: 13px 8px;
    font-weight: 800;
    cursor: pointer;
}

.feature-key.tested {
    background: rgba(16,185,129,0.25);
    color: #bbf7d0;
    border-color: rgba(16,185,129,0.65);
}

.feature-warning {
    background: rgba(245,158,11,0.12);
    border-color: rgba(245,158,11,0.35);
    color: #fed7aa;
}

.feature-success {
    background: rgba(16,185,129,0.12);
    border-color: rgba(16,185,129,0.35);
    color: #bbf7d0;
}

.feature-info {
    background: rgba(59,130,246,0.10);
    border-color: rgba(59,130,246,0.25);
    color: #bfdbfe;
}

.feature-display-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
}

.feature-display {
    height: 170px;
    border-radius: 9px;
    display: grid;
    place-items: center;
    font-weight: 900;
    border: 1px solid rgba(148,163,184,0.18);
    cursor: pointer;
    text-transform: uppercase;
    letter-spacing: 0.2em;
}

.feature-display.white { background: white; color: black; }
.feature-display.black { background: black; color: white; }
.feature-display.red { background: #dc2626; color: white; }
.feature-display.green { background: #16a34a; color: white; }
.feature-display.blue { background: #2563eb; color: white; }
.feature-display.cyan { background: #0891b2; color: white; }
.feature-display.gray { background: #6b7280; color: white; }
.feature-display.gradient { background: linear-gradient(90deg, black, white); color: #777; }
.feature-display.backlight { background: #050505; color: #333; }

.feature-fullscreen-test {
    position: fixed;
    inset: 0;
    z-index: 999999;
    display: grid;
    place-items: center;
    font-weight: 900;
    color: rgba(255,255,255,0.65);
}

.feature-skill-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
}

.feature-skill-btn {
    padding: 16px;
    border-radius: 12px;
    background: #162235;
    border: 1px solid #2a3a52;
    color: #cbd5e1;
    font-weight: 900;
    cursor: pointer;
}

.feature-skill-btn.active,
.feature-skill-btn:hover {
    color: #3b82f6;
    border-color: #2563eb;
    background: rgba(37,99,235,0.16);
}

.feature-compat-table {
    margin-top: 20px;
}

.feature-compat-row {
    display: grid;
    grid-template-columns: 1fr 1.3fr 1.3fr 1fr 1fr;
    gap: 18px;
    padding: 16px 0;
    border-top: 1px solid rgba(148,163,184,0.16);
    align-items: center;
}

.feature-compat-row.header {
    color: #64748b;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 12px;
}

.feature-report-actions {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 20px;
}

.feature-print-report {
    background: #ffffff;
    color: #0f172a;
    border-radius: 24px;
    padding: 30px;
}

.feature-print-report .feature-card {
    background: #ffffff;
    color: #0f172a;
    box-shadow: none;
    border: 1px solid #e2e8f0;
}

.feature-print-report .feature-row strong,
.feature-print-report .feature-row span {
    color: #0f172a;
}

.feature-report-header {
    display: flex;
    justify-content: space-between;
    border-bottom: 2px solid #e5e7eb;
    padding-bottom: 18px;
    margin-bottom: 24px;
}

.feature-logo {
    display: flex;
    gap: 14px;
    align-items: center;
}

.feature-logo-mark {
    width: 56px;
    height: 56px;
    border-radius: 16px;
    background: linear-gradient(135deg, #22d3ee, #3b82f6);
    display: grid;
    place-items: center;
    color: white;
    font-weight: 900;
}

.feature-report-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
}

@media print {
    .sidebar,
    .topbar,
    .environment-banner,
    .hero-grid,
    .feature-report-actions {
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
    .feature-row,
    .feature-compat-row {
        grid-template-columns: 1fr;
    }

    .feature-key-grid {
        grid-template-columns: repeat(4, 1fr);
    }

    .feature-skill-grid,
    .feature-display-grid,
    .feature-report-grid {
        grid-template-columns: 1fr;
    }
}
'''

if "feature_pages_fix" not in css:
    css_path.write_text(css + "\n/* feature_pages_fix */\n" + extra_css)
else:
    css_path.write_text(css)

print("Feature pages patch applied: Keyboard Test, Display Test, Skill Suitability, Reports.")
