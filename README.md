<div align="center">

<img src="https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white" />
<img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/License-MIT-3fb950?style=for-the-badge" />
<img src="https://img.shields.io/badge/Version-1.2.0-238636?style=for-the-badge" />

# 🛡️ SCIT-BOSS ADVANCED SECURITY CENTER

**A professional Windows spyware, keylogger, and suspicious-process detector with a premium dark UI, real-time monitoring, and reversible quarantine.**

Developed by **SHAWN CHOWDHURY**

[🌐 softkeybazar.com](https://www.softkeybazar.com) • [🌐 scitboss.com](https://www.scitboss.com) • [🌐 crackybay.com](https://www.crackybay.com)

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🔍 Detection Engines
- **Spyware Detection** — known-suspicious process names, unsigned executables, invalid signatures, temp-folder launches
- **Keylogger Heuristics** — multi-indicator confidence scoring (never false-flags legitimate input apps)
- **Script Scanner** — 16 real IOC patterns for `.py`, `.ps1`, `.bat`, `.vbs`, `.js`, `.hta`
- **Startup Audit** — 5 registry Run keys + 2 startup folders + scheduled tasks
- **Parent–Child Analysis** — flags `powershell.exe` spawned by `winword.exe`, etc.

</td>
<td width="50%">

### 🛠️ Response & Control
- **Real-Time Monitoring** — 10-second process + file snapshot diff, cancelable anytime
- **Quarantine (reversible)** — move-to-vault, never permanent delete until user confirms
- **Restore from Quarantine** — original path preserved, SHA-256 recorded
- **Auto-Elevation** — UAC prompt on launch for both `.py` and `.exe`
- **Reports** — export professional HTML + TXT with full forensic detail
- **Protected Paths** — System32, SysWOW64, WinSxS, Defender are *never* touched

</td>
</tr>
</table>

---

## 🎨 Premium Dark UI

```
┌──────────────────────────────────────────────────────────────────────┐
│ 🛡  SCIT-BOSS ADVANCED SECURITY CENTER         ● ADMINISTRATOR       │
├────────────────┬─────────────────────────────────────────────────────┤
│ NAVIGATION     │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐                │
│                │  │Status│ │Procs │ │Susp. │ │Threat│                │
│ 🏠 Dashboard   │  │  OK  │ │ 214  │ │  3   │ │  0   │                │
│ ⚡ Quick Scan  │  └──────┘ └──────┘ └──────┘ └──────┘                │
│ 🔍 Full Scan   │  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░                │
│ 📁 Custom      │  Ready — select a scan to begin.                     │
│ ⚙ Process      │  ┌───────────────────────────────────────────────┐  │
│ 📜 Script      │  │ DETECTIONS                                    │  │
│ 🚀 Startup     │  │ Time   Type     Name    Score  Conf   Reason  │  │
│ 📅 Tasks       │  │ ─────  ───────  ──────  ─────  ─────  ──────  │  │
│ 🛡 Full Audit  │  └───────────────────────────────────────────────┘  │
│ 📦 Quarantine  │  [Quarantine] [Stop] [Real-Time] [Export] [Cancel]  │
│ 📄 Reports     │                                                     │
│ ⚙ Settings     │                                                     │
│ ℹ About        │                                                     │
├────────────────┴─────────────────────────────────────────────────────┤
│ Developed by SHAWN CHOWDHURY  •  softkeybazar  |  scitboss  |  crackybay │
└──────────────────────────────────────────────────────────────────────┘
```

- Compact **960 × 620** window — fits 1366 × 768 laptops perfectly
- Dark **GitHub-style** palette (`#0d1117` background, `#3fb950` accent)
- Emoji-icon sidebar, color-accented stat cards, smooth hover states
- Zero external UI libraries — pure `tkinter` / `ttk`

---

## 🚀 Getting Started

### 📥 Installation

#### **Option 1 — Download the EXE (recommended)**

1. Go to the [**Releases**](https://github.com/scitboss/scitboss-security-center/releases) page
2. Download the latest **`scitboss_security_center.exe`**
3. Double-click to run — **no installation required** ✅

> ⚙️ On first launch, Windows UAC will prompt for administrator privileges — this is required for full process and startup inspection.

#### **Option 2 — Run from Source (for developers)**

```bash
# Clone the repository
git clone https://github.com/YOUR-USERNAME/scitboss-security-center.git
cd scitboss-security-center

# No pip install required — standard library only!
python scitboss_security_center.py
```

Python **3.8+** required. All dependencies are part of the Python standard library.

---

**`version.txt`** (optional — Windows file properties):

```python
VSVersionInfo(
  ffi=FixedFileInfo(filevers=(1,2,0,0), prodvers=(1,2,0,0)),
  kids=[StringFileInfo([StringTable('040904B0',[
    StringStruct('CompanyName','SHAWN CHOWDHURY'),
    StringStruct('FileDescription','SCIT-BOSS Advanced Security Center'),
    StringStruct('ProductName','SCIT-BOSS'),
    StringStruct('FileVersion','1.2.0.0'),
    StringStruct('ProductVersion','1.2.0.0')])]),
    VarFileInfo([VarStruct('Translation',[1033,1200])])]
)
```

The resulting `dist/Auto_Admin_Hunter.exe` will **auto-request administrator privileges** on every launch — no shortcuts, no manual `runas` needed.

---

## 🗂️ Project Structure

```
scitboss-security-center/
│
├── scitboss_security_center.py   # ← entire app, single file
├── app.ico                       # ← optional icon for PyInstaller
├── version.txt                   # ← optional Windows metadata
├── README.md                     # ← you are here
└── LICENSE
```

Runtime data (created automatically, per-machine):

```
%PROGRAMDATA%\SCITBOSS\
├── Quarantine\      ← moved threats (reversible)
├── Logs\            ← HTML / TXT reports
├── config.json      ← user settings
└── quarantine.json  ← quarantine metadata
```

---

## 🕹️ Usage Walkthrough

| Step | Action |
|:--:|---|
| **1** | Launch the app — UAC prompt → approve → green **ADMINISTRATOR** badge appears |
| **2** | Click **⚡ Quick Scan** to inspect all running processes |
| **3** | Review findings in the **Detections** table — score 80+ = High confidence |
| **4** | Select a row → **Quarantine** → confirm dialog → file is moved to vault |
| **5** | Toggle **Real-Time** to monitor new processes and Downloads/Temp files live |
| **6** | Click **📄 Reports** to export a full HTML + TXT forensic report |

---

## 🛡️ Safety Guarantees

| Guarantee | Implementation |
|---|---|
| **No system file destruction** | `PROTECTED` path list blocks System32, SysWOW64, WinSxS, Defender |
| **Reversible removals** | Every threat is *moved* to quarantine, never deleted |
| **User confirmation** | Uncertain detections (score < 80) require manual approval |
| **Forensic preservation** | SHA-256, original path, timestamp recorded for every action |
| **No privilege escalation tricks** | Only standard `ShellExecuteW(..., "runas", ...)` UAC prompt |

---

## ⚠️ Honest Limitations

This tool **does not** and **cannot** do the following — and we will never pretend it does:

| Not Supported | Reason |
|---|---|
| Detect in-memory keyboard hooks (`WH_KEYBOARD_LL`) | Requires ETW or kernel driver access — impossible with stdlib |
| Read process memory for signature matching | Requires `ReadProcessMemory` + signature engine |
| Bundled malware signature database | No external DB included — detection is **heuristic only** |
| Native Windows 10 toast notifications | Requires `win10toast` / `plyer` — we use `msg.exe` fallback |
| Disable Windows Defender / Firewall | Explicitly **never** performed |

All detections in this application are based on **real, checkable indicators** — process path, digital signature status, hash, command-line patterns, persistence entries, and parent-child relationships — each weighted into a **confidence score**. A detection at ≥ 80 is "High confidence"; below that, the tool recommends manual review rather than declaring a verdict.

---

## 🧪 Tested On

| OS | Version | Status |
|---|---|---|
| Windows 10 | 21H2 / 22H2 | ✅ |
| Windows 11 | 22H2 / 23H2 | ✅ |
| Python | 3.8 / 3.10 / 3.11 / 3.12 | ✅ |
| PyInstaller | 5.x / 6.x | ✅ |

---

## 🤝 Contributing

Pull requests welcome. Please:

1. Fork the repo and create a feature branch
2. Keep the app **single-file** and **stdlib-only**
3. Test on both Windows 10 and 11 before submitting
4. Include a short description of what was changed and why

---

## 📜 License

Released under the **MIT License** — free for personal and commercial use.

---

## 👨‍💻 Developer

<div align="center">

**SHAWN CHOWDHURY**

[![Website](https://img.shields.io/badge/softkeybazar.com-238636?style=for-the-badge&logo=google-chrome&logoColor=white)](https://www.softkeybazar.com)
[![Website](https://img.shields.io/badge/scitboss.com-238636?style=for-the-badge&logo=google-chrome&logoColor=white)](https://www.scitboss.com)
[![Website](https://img.shields.io/badge/crackybay.com-238636?style=for-the-badge&logo=google-chrome&logoColor=white)](https://www.crackybay.com)

*Built with ❤️ for the Windows security community*

</div>

---

<div align="center">

⭐ **If this project helped you, please give it a star!** ⭐

</div>
