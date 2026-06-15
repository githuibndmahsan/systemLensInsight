# SystemLens — Hardware Intelligence & Health Assessment Platform

**SystemLens** is a professional hardware intelligence platform that scans a computer’s accessible live hardware data and presents it in a clean SaaS-style dashboard.

It is designed for students, buyers, sellers, IT technicians, repair shops, organizations, and hardware reviewers who need quick, understandable, and trustworthy system information.

---

## Core Purpose

SystemLens helps users understand:

- What hardware is inside the system
- Whether the device is suitable for specific professional tasks
- Basic, detailed, and health-level system information
- Keyboard response testing
- Display/LCD/LED visual testing
- Hardware report export in JSON, PDF, PNG, and print format

---

## Important Accuracy Rule

SystemLens follows a **No Fake Specs** principle.

If a value cannot be detected by software, it is shown as:

- `Not Available`
- `Restricted`
- `Requires Elevation`
- `Requires Local Agent`
- `Manual Inspection Required`

SystemLens does **not** invent serial numbers, RAM models, SSD health, GPU details, or display panel details.

---

## Features

### Level 1 — Basic Specs

Quick overview for general users, buyers, and sellers:

- Device name
- Operating system
- CPU
- RAM
- Storage / SSD
- GPU availability
- Display/LCD/LED information
- Battery information

---

### Level 2 — Deep Hardware Details

Detailed hardware intelligence for IT teams and technicians:

- CPU deep analysis
- Cache details
- RAM details
- Storage details
- Motherboard and BIOS
- GPU analysis
- Display data
- Network adapters
- Peripheral devices

---

### Level 3 — Health Diagnostics

Basic health and condition indicators:

- RAM usage health
- Storage usage health
- Battery health indicators
- Cooling system assessment
- Keyboard response status
- Display inspection guidance
- Overall health score

---

## Device Tests

### Keyboard Test

SystemLens includes a manual keyboard response test.

Important:

- Keyboard test accepts **physical keyboard key presses only**
- Mouse/touchpad clicks do not mark keys as tested
- Green keys indicate tested keys
- Physical damage, water damage, and intermittent faults still require manual inspection

---

### Display Test

SystemLens includes visual LCD/LED test patterns:

- White
- Black
- Red
- Green
- Blue
- Cyan
- Gray
- Gradient
- Dead pixel check
- Backlight check

Display test helps users manually inspect:

- Dead pixels
- Screen lines
- Flickering
- Backlight bleeding
- Brightness uniformity
- Color patches
- Physical panel defects

---

## Skill Suitability Check

SystemLens compares the scanned hardware against minimum practical requirements for professional use cases:

- Office Work
- Online Classes
- Programming
- Web Development
- Mobile Development
- Graphic Design
- UI/UX Design
- Video Editing
- Gaming
- Cybersecurity
- AI / Machine Learning
- Business Use
- Enterprise Deployment

The suitability check uses live detected values such as:

- CPU
- RAM
- Free storage
- GPU availability
- Display availability

Missing values are not guessed.

---

## Reports

SystemLens can export professional hardware reports in:

- JSON
- PDF
- PNG
- Print format

Reports include:

- CPU and cache
- Board / BIOS
- RAM
- SSD / storage
- LCD / LED display
- Battery
- GPU
- Health score
- Keyboard test result
- Suitability summary

---

## Local vs Cloud Scanning

SystemLens can only scan the machine where the backend is running.

| Environment | What It Scans |
|---|---|
| Local Mac / Windows / Linux | Your real computer |
| GitHub Codespaces | Codespaces cloud machine |
| Vercel | Vercel server environment |
| Netlify | Netlify environment |
| Hostinger shared hosting | Hosting server, not visitor laptop |

To scan a visitor’s real laptop from a cloud dashboard, SystemLens will need a future **Local Agent**.

---

## Recommended Architecture

Current version:

```text
Local Flask App
→ Live hardware scan
→ Dashboard display
→ JSON / PDF / PNG export