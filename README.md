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
git clone https://github.com/scitboss/scitboss_security_center.git
cd scitboss_security_center

# No pip install required — standard library only!
python scitboss_security_center.py
```

Python **3.8+** required. All dependencies are part of the Python standard library.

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
2. Test on both Windows 10 and 11 before submitting
3. Include a short description of what was changed and why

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
