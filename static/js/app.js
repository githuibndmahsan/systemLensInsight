let latestScan = null;
let keyboardTest = {
    tested: false,
    typed_text: "",
    key_count: 0,
    status: "Not Tested"
};

const scanBtn = document.getElementById("scanBtn");
const environmentBanner = document.getElementById("environmentBanner");

const deviceName = document.getElementById("deviceName");
const osName = document.getElementById("osName");
const cpuSummary = document.getElementById("cpuSummary");
const cpuUsage = document.getElementById("cpuUsage");
const ramSummary = document.getElementById("ramSummary");
const ramUsage = document.getElementById("ramUsage");
const storageSummary = document.getElementById("storageSummary");
const storageUsage = document.getElementById("storageUsage");

const basicGrid = document.getElementById("basicGrid");
const advancedGrid = document.getElementById("advancedGrid");
const healthGrid = document.getElementById("healthGrid");
const rawOutput = document.getElementById("rawOutput");

function valueOrNA(value) {
    if (value === null || value === undefined || value === "") return "Not Available";
    return value;
}

function shortText(value, limit = 700) {
    value = valueOrNA(value).toString();
    return value.length > limit ? value.slice(0, limit) + "..." : value;
}

function makeCard(title, data) {
    const card = document.createElement("div");
    card.className = "info-card";

    const heading = document.createElement("h3");
    heading.textContent = title;
    card.appendChild(heading);

    const table = document.createElement("div");
    table.className = "info-table";

    Object.entries(data || {}).forEach(([key, value]) => {
        if (typeof value === "object" && value !== null) {
            value = JSON.stringify(value, null, 2);
        }

        const row = document.createElement("div");
        row.className = "info-row";

        const k = document.createElement("span");
        k.className = "info-key";
        k.textContent = key.replaceAll("_", " ");

        const v = document.createElement("span");
        v.className = "info-value";
        v.textContent = valueOrNA(value);

        row.appendChild(k);
        row.appendChild(v);
        table.appendChild(row);
    });

    card.appendChild(table);
    return card;
}

function reportRow(key, value) {
    return `
        <div class="report-row">
            <div class="report-key">${key.replaceAll("_", " ")}</div>
            <div class="report-value">${valueOrNA(value)}</div>
        </div>
    `;
}

function reportCard(title, rows) {
    return `
        <div class="report-card">
            <h3>${title}</h3>
            ${rows}
        </div>
    `;
}

function setActiveTab(tabName) {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((panel) => panel.classList.remove("active"));

    const tab = document.querySelector(`.tab[data-tab="${tabName}"]`);
    const panel = document.getElementById(tabName);

    if (tab) tab.classList.add("active");
    if (panel) panel.classList.add("active");
}

function setActiveSidebar(label) {
    document.querySelectorAll(".nav-item").forEach((button) => {
        button.classList.remove("active");
        if (button.textContent.trim().toLowerCase() === label.toLowerCase()) {
            button.classList.add("active");
        }
    });
}

function ensureScan() {
    if (!latestScan) {
        alert("Please click New Scan first.");
        return false;
    }
    return true;
}

function renderEnvironment(env) {
    if (!env) return;
    environmentBanner.textContent = env.message;
    environmentBanner.className = env.mode === "cloud_demo" ? "environment-banner warning" : "environment-banner success";
}

function renderSummary(data) {
    const system = data.system || {};
    const cpu = data.cpu || {};
    const ram = data.ram || {};
    const storage = data.storage || {};

    deviceName.textContent = valueOrNA(system.device_name);
    osName.textContent = `${valueOrNA(system.operating_system)} ${valueOrNA(system.os_release)}`;

    cpuSummary.textContent = valueOrNA(cpu.cpu_brand || cpu.processor_name || cpu.chip_brand);
    cpuUsage.textContent = `Usage: ${valueOrNA(cpu.current_usage_percent)}%`;

    ramSummary.textContent = `${valueOrNA(ram.total_ram_gb)} GB`;
    ramUsage.textContent = `Usage: ${valueOrNA(ram.ram_usage_percent)}%`;

    if (storage.summary) {
        storageSummary.textContent = `${valueOrNA(storage.summary.total_storage_gb)} GB`;
        storageUsage.textContent = `Free: ${valueOrNA(storage.summary.free_storage_gb)} GB`;
    }
}

function renderBasic(data) {
    basicGrid.innerHTML = "";

    basicGrid.appendChild(makeCard("System", {
        device_name: data.system?.device_name,
        operating_system: data.system?.operating_system,
        os_version: data.system?.os_version,
        architecture: data.system?.architecture,
        hardware_model: data.system?.hardware_model,
        serial_number: data.system?.serial_number
    }));

    basicGrid.appendChild(makeCard("CPU", {
        processor_name: data.cpu?.cpu_brand || data.cpu?.processor_name,
        physical_cores: data.cpu?.physical_cores,
        logical_threads: data.cpu?.logical_threads,
        current_usage_percent: data.cpu?.current_usage_percent,
        current_frequency_mhz: data.cpu?.current_frequency_mhz,
        l1_cache: data.cpu?.cpu_l1_cache,
        l2_cache: data.cpu?.cpu_l2_cache,
        l3_cache: data.cpu?.cpu_l3_cache
    }));

    basicGrid.appendChild(makeCard("Motherboard / Board", {
        board_detected: data.motherboard?.board_detected,
        hardware_model: data.motherboard?.hardware_model,
        board_id: data.motherboard?.board_id,
        serial_number: data.motherboard?.serial_number,
        firmware: data.motherboard?.boot_rom_version
    }));

    basicGrid.appendChild(makeCard("RAM", {
        total_ram_gb: data.ram?.total_ram_gb,
        available_ram_gb: data.ram?.available_ram_gb,
        used_ram_gb: data.ram?.used_ram_gb,
        ram_usage_percent: data.ram?.ram_usage_percent
    }));

    basicGrid.appendChild(makeCard("Battery", {
        battery_present: data.battery?.battery_present,
        charge_percent: data.battery?.charge_percent,
        power_plugged: data.battery?.power_plugged,
        cycle_count: data.battery?.cycle_count,
        condition: data.battery?.condition,
        maximum_capacity: data.battery?.maximum_capacity
    }));

    if (data.storage?.summary) {
        basicGrid.appendChild(makeCard("SSD / Storage", data.storage.summary));
    }

    basicGrid.appendChild(makeCard("GPU", {
        gpu_detected: data.gpu?.gpu_detected,
        graphics_details: shortText(data.gpu?.graphics_details)
    }));

    basicGrid.appendChild(makeCard("LCD / LED Display", {
        display_detected: data.display?.display_detected,
        panel_type: data.display?.panel_type,
        display_details: shortText(data.display?.display_details)
    }));
}

function renderAdvanced(data) {
    advancedGrid.innerHTML = "";
    advancedGrid.appendChild(makeCard("Advanced System Evidence", data.system));
    advancedGrid.appendChild(makeCard("Advanced CPU Evidence", data.cpu));
    advancedGrid.appendChild(makeCard("Advanced Board Evidence", data.motherboard));
    advancedGrid.appendChild(makeCard("Advanced RAM Evidence", data.ram));
    advancedGrid.appendChild(makeCard("Advanced Storage Evidence", data.storage));
    advancedGrid.appendChild(makeCard("Advanced Display Evidence", data.display));
    advancedGrid.appendChild(makeCard("Advanced GPU Evidence", data.gpu));
    advancedGrid.appendChild(makeCard("Advanced Battery Evidence", data.battery));
}

function calculateHealth(data) {
    const ramUsage = Number(data.ram?.ram_usage_percent || 0);
    const storageUsage = Number(data.storage?.summary?.used_storage_gb || 0);
    const storageTotal = Number(data.storage?.summary?.total_storage_gb || 0);
    const batteryPercent = Number(data.battery?.charge_percent || 0);
    const storagePercent = storageTotal > 0 ? Math.round((storageUsage / storageTotal) * 100) : 0;

    let score = 100;
    if (ramUsage > 85) score -= 20;
    else if (ramUsage > 70) score -= 10;

    if (storagePercent > 90) score -= 25;
    else if (storagePercent > 80) score -= 12;

    if (data.battery?.battery_present && batteryPercent < 20 && !data.battery?.power_plugged) score -= 10;

    let status = "Good";
    if (score < 60) status = "Needs Attention";
    else if (score < 80) status = "Fair";

    return {
        overall_score: score,
        status,
        ram_usage_percent: `${ramUsage}%`,
        storage_usage_percent: `${storagePercent}%`,
        battery_charge: data.battery?.battery_present ? `${batteryPercent}%` : "No battery detected",
        recommendation: "This is a basic health estimate. Deeper health requires SMART, battery cycle health, display test, keyboard test, and stress testing."
    };
}

function renderHealth(data) {
    healthGrid.innerHTML = "";
    healthGrid.appendChild(makeCard("Overall Health", calculateHealth(data)));
    healthGrid.appendChild(makeCard("Keyboard Test", keyboardTest));
    healthGrid.appendChild(makeCard("Battery Health", {
        battery_present: data.battery?.battery_present,
        charge_percent: data.battery?.charge_percent,
        cycle_count: data.battery?.cycle_count,
        condition: data.battery?.condition,
        maximum_capacity: data.battery?.maximum_capacity
    }));
}

function buildProfessionalReport(data) {
    const now = new Date().toLocaleString();

    const reportHtml = `
        <div class="report-actions">
            <button id="downloadJsonBtn" class="primary-btn small-btn">Download JSON</button>
            <button id="downloadPdfBtn" class="primary-btn small-btn">Download PDF</button>
            <button id="downloadPngBtn" class="primary-btn small-btn">Download PNG</button>
            <button onclick="window.print()" class="primary-btn small-btn">Print</button>
        </div>

        <div id="printReport" class="print-report">
            <div class="report-header">
                <div class="report-logo">
                    <div class="report-logo-mark">SL</div>
                    <div>
                        <h2>SystemLens</h2>
                        <p>Live Hardware Intelligence Report</p>
                    </div>
                </div>
                <div class="report-meta">
                    <strong>Report Generated</strong><br>
                    ${now}<br><br>
                    <strong>Mode</strong><br>
                    ${data.environment?.mode}
                </div>
            </div>

            <div class="report-title">
                <h1>Professional Basic Hardware Report</h1>
                <p>Only detected live data is shown. Unavailable values are clearly marked as Not Available.</p>
            </div>

            <div class="keyboard-test-box">
                <strong>Keyboard Working Test</strong>
                <p>Type a few keys below. If text appears correctly, keyboard input is considered working.</p>
                <input id="keyboardInput" class="keyboard-input" placeholder="Type here to test keyboard..." />
                <div id="keyboardStatus" class="keyboard-status">Status: ${keyboardTest.status}</div>
            </div>

            <div class="report-grid">
                ${reportCard("CPU & Cache", 
                    reportRow("Processor", data.cpu?.cpu_brand || data.cpu?.processor_name) +
                    reportRow("Physical Cores", data.cpu?.physical_cores) +
                    reportRow("Logical Threads", data.cpu?.logical_threads) +
                    reportRow("Current Usage", `${valueOrNA(data.cpu?.current_usage_percent)}%`) +
                    reportRow("L1 Cache", data.cpu?.cpu_l1_cache) +
                    reportRow("L2 Cache", data.cpu?.cpu_l2_cache) +
                    reportRow("L3 Cache", data.cpu?.cpu_l3_cache)
                )}

                ${reportCard("Board / Motherboard", 
                    reportRow("Board Detected", data.motherboard?.board_detected) +
                    reportRow("Hardware Model", data.motherboard?.hardware_model) +
                    reportRow("Board ID", data.motherboard?.board_id) +
                    reportRow("Serial Number", data.motherboard?.serial_number) +
                    reportRow("Firmware", data.motherboard?.boot_rom_version)
                )}

                ${reportCard("RAM", 
                    reportRow("Total RAM", `${valueOrNA(data.ram?.total_ram_gb)} GB`) +
                    reportRow("Available RAM", `${valueOrNA(data.ram?.available_ram_gb)} GB`) +
                    reportRow("Used RAM", `${valueOrNA(data.ram?.used_ram_gb)} GB`) +
                    reportRow("Usage", `${valueOrNA(data.ram?.ram_usage_percent)}%`)
                )}

                ${reportCard("SSD / Storage", 
                    reportRow("Total Storage", `${valueOrNA(data.storage?.summary?.total_storage_gb)} GB`) +
                    reportRow("Used Storage", `${valueOrNA(data.storage?.summary?.used_storage_gb)} GB`) +
                    reportRow("Free Storage", `${valueOrNA(data.storage?.summary?.free_storage_gb)} GB`) +
                    reportRow("Partitions", data.storage?.summary?.partition_count)
                )}

                ${reportCard("LCD / LED Display", 
                    reportRow("Display Detected", data.display?.display_detected) +
                    reportRow("Panel Type", data.display?.panel_type) +
                    reportRow("Display Specs", shortText(data.display?.display_details, 450))
                )}

                ${reportCard("Battery", 
                    reportRow("Battery Present", data.battery?.battery_present) +
                    reportRow("Charge", `${valueOrNA(data.battery?.charge_percent)}%`) +
                    reportRow("Power Plugged", data.battery?.power_plugged) +
                    reportRow("Cycle Count", data.battery?.cycle_count) +
                    reportRow("Condition", data.battery?.condition) +
                    reportRow("Maximum Capacity", data.battery?.maximum_capacity)
                )}

                ${reportCard("GPU", 
                    reportRow("GPU Available", data.gpu?.gpu_detected) +
                    reportRow("GPU Specs", shortText(data.gpu?.graphics_details, 450))
                )}

                ${reportCard("Keyboard", 
                    reportRow("Tested", keyboardTest.tested ? "Yes" : "No") +
                    reportRow("Typed Characters", keyboardTest.key_count) +
                    reportRow("Status", keyboardTest.status)
                )}
            </div>
        </div>
    `;

    const reportsPanel = document.getElementById("reports");
    reportsPanel.innerHTML = reportHtml;

    const keyboardInput = document.getElementById("keyboardInput");
    const keyboardStatus = document.getElementById("keyboardStatus");

    keyboardInput.addEventListener("input", () => {
        keyboardTest.tested = keyboardInput.value.length > 0;
        keyboardTest.typed_text = keyboardInput.value;
        keyboardTest.key_count = keyboardInput.value.length;
        keyboardTest.status = keyboardInput.value.length > 0 ? "Keyboard Input Working" : "Not Tested";
        keyboardStatus.textContent = `Status: ${keyboardTest.status} | Characters typed: ${keyboardTest.key_count}`;
        renderHealth(latestScan);
    });

    document.getElementById("downloadJsonBtn").addEventListener("click", downloadJsonReport);
    document.getElementById("downloadPdfBtn").addEventListener("click", downloadPdfReport);
    document.getElementById("downloadPngBtn").addEventListener("click", downloadPngReport);
}

async function loadEnvironment() {
    try {
        const response = await fetch("/api/environment");
        const env = await response.json();
        renderEnvironment(env);
    } catch {
        environmentBanner.textContent = "Unable to detect runtime environment.";
        environmentBanner.className = "environment-banner warning";
    }
}

async function runScan() {
    scanBtn.disabled = true;
    scanBtn.textContent = "Scanning...";

    try {
        const response = await fetch("/api/scan");
        if (!response.ok) throw new Error(`Scan failed with status ${response.status}`);

        const data = await response.json();
        latestScan = data;

        renderEnvironment(data.environment);
        renderSummary(data);
        renderBasic(data);
        renderAdvanced(data);
        renderHealth(data);
        buildProfessionalReport(data);
        rawOutput.textContent = JSON.stringify(data, null, 2);

        scanBtn.textContent = "Scan Again";
        setActiveSidebar("Live Scan");
        setActiveTab("basic");
    } catch (error) {
        rawOutput.textContent = error.message;
        alert("Scan failed. On Vercel, real laptop scanning is not available. Test /api/scan or run locally for accurate hardware scan.");
        scanBtn.textContent = "New Scan";
    } finally {
        scanBtn.disabled = false;
    }
}

function downloadJsonReport() {
    if (!ensureScan()) return;

    const data = {
        ...latestScan,
        keyboard_test: keyboardTest
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `systemlens-hardware-report-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

async function downloadPngReport() {
    if (!ensureScan()) return;

    const reportArea = document.getElementById("printReport");
    const canvas = await html2canvas(reportArea, {
        backgroundColor: "#ffffff",
        scale: 2
    });

    const url = canvas.toDataURL("image/png");
    const a = document.createElement("a");
    a.href = url;
    a.download = `systemlens-hardware-report-${Date.now()}.png`;
    a.click();
}

async function downloadPdfReport() {
    if (!ensureScan()) return;

    const reportArea = document.getElementById("printReport");
    const canvas = await html2canvas(reportArea, {
        backgroundColor: "#ffffff",
        scale: 2
    });

    const imgData = canvas.toDataURL("image/png");
    const { jsPDF } = window.jspdf;

    const pdf = new jsPDF("p", "mm", "a4");
    const pageWidth = 210;
    const pageHeight = 297;
    const imgWidth = pageWidth;
    const imgHeight = (canvas.height * imgWidth) / canvas.width;

    let heightLeft = imgHeight;
    let position = 0;

    pdf.addImage(imgData, "PNG", 0, position, imgWidth, imgHeight);
    heightLeft -= pageHeight;

    while (heightLeft > 0) {
        position = heightLeft - imgHeight;
        pdf.addPage();
        pdf.addImage(imgData, "PNG", 0, position, imgWidth, imgHeight);
        heightLeft -= pageHeight;
    }

    pdf.save(`systemlens-hardware-report-${Date.now()}.pdf`);
}

function handleSidebarClick(label) {
    setActiveSidebar(label);

    if (label === "Dashboard") {
        setActiveTab("basic");
        return;
    }

    if (label === "Live Scan") {
        runScan();
        return;
    }

    if (label === "Hardware") {
        if (!ensureScan()) return;
        setActiveTab("advanced");
        return;
    }

    if (label === "Health") {
        if (!ensureScan()) return;
        renderHealth(latestScan);
        setActiveTab("health");
        return;
    }

    if (label === "Reports") {
        if (!ensureScan()) return;
        buildProfessionalReport(latestScan);
        setActiveTab("reports");
        return;
    }
}

document.querySelectorAll(".tab").forEach((button) => {
    button.addEventListener("click", () => {
        if (["advanced", "health", "reports", "raw"].includes(button.dataset.tab) && !latestScan) {
            alert("Please click New Scan first.");
            return;
        }

        if (button.dataset.tab === "reports") {
            buildProfessionalReport(latestScan);
        }

        setActiveTab(button.dataset.tab);
    });
});

document.querySelectorAll(".nav-item").forEach((button) => {
    button.addEventListener("click", () => {
        handleSidebarClick(button.textContent.trim());
    });
});

scanBtn.addEventListener("click", runScan);
loadEnvironment();
