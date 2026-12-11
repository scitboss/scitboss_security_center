"""
SCIT-BOSS ADVANCED SECURITY CENTER
Developed by: SHAWN CHOWDHURY
Web: www.softkeybazar.com | www.scitboss.com | www.crackybay.com

"""

import os, sys, json, time, hashlib, threading, queue, subprocess, shutil
import ctypes, ctypes.wintypes as wt
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from pathlib import Path

# ----------------------------------------------------------------------------
# Auto-elevation (works for BOTH .py and .exe)
# ----------------------------------------------------------------------------
def is_admin():
    try: return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception: return False

def relaunch_as_admin():
    """Relaunch self with UAC prompt. Works for .py and .exe (PyInstaller)."""
    try:
        if getattr(sys, "frozen", False):
            # PyInstaller EXE — sys.executable IS the exe
            exe = sys.executable
            params = "--no-elevate"   # already elevated after relaunch
        else:
            # Plain .py — relaunch via python.exe script.py --no-elevate
            exe = sys.executable
            script = os.path.abspath(sys.argv[0])
            params = f'"{script}" --no-elevate'
        rc = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", exe, params, None, 1)
        return rc > 32   # ShellExecuteW returns >32 on success
    except Exception:
        return False

# Must run BEFORE Tkinter is created
if __name__ == "__main__":
    already_tried = "--no-elevate" in sys.argv
    if not is_admin() and not already_tried:
        if relaunch_as_admin():
            sys.exit(0)
        # If UAC was declined, continue in standard user mode

# ----------------------------------------------------------------------------
# Constants & Paths
# ----------------------------------------------------------------------------
APP_TITLE   = "SCIT-BOSS ADVANCED SECURITY CENTER"
APP_VERSION = "1.2.0"
APP_DIR     = Path(os.environ.get("PROGRAMDATA", os.path.expanduser("~"))) / "SCITBOSS"
QUAR_DIR    = APP_DIR / "Quarantine"
LOG_DIR     = APP_DIR / "Logs"
CFG_FILE    = APP_DIR / "config.json"
QDB_FILE    = APP_DIR / "quarantine.json"
for d in (APP_DIR, QUAR_DIR, LOG_DIR):
    try: d.mkdir(parents=True, exist_ok=True)
    except Exception: pass

PROTECTED = [r"c:\windows\system32", r"c:\windows\syswow64",
             r"c:\windows\winsxs", r"c:\program files\windows defender",
             r"c:\programdata\microsoft\windows defender"]

SUSPICIOUS_NAMES = {
    "keylogger","keyspy","spyagent","spybot","hookdump",
    "ardamax","revealer","actualkeylogger","pykeylogger",
    "keycap","kidlogger","perfectkeylogger","refog",
    "staffcop","workexaminer","spytech","netbull",
}
SCRIPT_PATTERNS = [
    ("Invoke-Expression","PowerShell IEX obfuscation"),
    ("IEX(","PowerShell IEX obfuscation"),
    ("-EncodedCommand","PowerShell encoded payload"),
    ("DownloadString(","PowerShell download cradle"),
    ("WebClient","PowerShell network loader"),
    ("FromBase64String","Base64 decoded payload"),
    ("GetAsyncKeyState","Keyboard state polling"),
    ("SetWindowsHookEx","Keyboard hook API"),
    ("GetKeyboardState","Keyboard state API"),
    ("pynput","Python input hook library"),
    ("keyboard.on_press","Python keyboard hook"),
    ("RegisterRawInputDevices","Raw input capture"),
    ("schtasks /create","Scheduled task persistence"),
    ("reg add","Registry persistence"),
    ("HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run","Run-key persistence"),
    ("-WindowStyle Hidden","Hidden window execution"),
    ("-ExecutionPolicy Bypass","Policy bypass"),
]
SCRIPT_EXT = {".py",".pyw",".ps1",".bat",".cmd",".vbs",".js",".hta",".scr",
              ".exe",".dll"}

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def sha256(path):
    h = hashlib.sha256()
    try:
        with open(path,"rb") as f:
            while True:
                b = f.read(65536)
                if not b: break
                h.update(b)
    except Exception: return None
    return h.hexdigest()

def run_ps(cmd, timeout=20):
    try:
        p = subprocess.run(
            ["powershell","-NoProfile","-NonInteractive","-Command", cmd],
            capture_output=True, text=True, timeout=timeout,
            creationflags=0x08000000)
        return p.stdout.strip(), p.stderr.strip()
    except Exception as e:
        return "", str(e)

def is_protected(path):
    try:
        p = str(Path(path).resolve()).lower()
        return any(p.startswith(x) for x in PROTECTED)
    except Exception: return False

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def notify(title, msg):
    try:
        subprocess.run(["msg","*",f"{title}: {msg}"],
                       capture_output=True, timeout=3)
    except Exception: pass

# ----------------------------------------------------------------------------
# WinVerifyTrust — real digital signature check
# ----------------------------------------------------------------------------
class GUID(ctypes.Structure):
    _fields_ = [("Data1", wt.DWORD),("Data2", wt.WORD),
                ("Data3", wt.WORD),("Data4", ctypes.c_ubyte*8)]

WINTRUST_ACTION_GENERIC_VERIFY_V2 = GUID(
    0x00AAC56B,0xCD44,0x11D0,
    (ctypes.c_ubyte*8)(0x8C,0xC2,0x00,0xC0,0x4F,0xC2,0x95,0xEE))

class WINTRUST_FILE_INFO(ctypes.Structure):
    _fields_ = [("cbStruct", wt.DWORD),
                ("pcwszFilePath", wt.LPCWSTR),
                ("hFile", wt.HANDLE),
                ("pgKnownSubject", ctypes.POINTER(GUID))]

class WINTRUST_DATA(ctypes.Structure):
    _fields_ = [("cbStruct", wt.DWORD),
                ("pPolicyCallbackData", ctypes.c_void_p),
                ("pSIPClientData", ctypes.c_void_p),
                ("dwUIChoice", wt.DWORD),
                ("fdwRevocationChecks", wt.DWORD),
                ("dwUnionChoice", wt.DWORD),
                ("pFile", ctypes.POINTER(WINTRUST_FILE_INFO)),
                ("dwStateAction", wt.DWORD),
                ("hWVTStateData", wt.HANDLE),
                ("pwszURLReference", wt.LPCWSTR),
                ("dwProvFlags", wt.DWORD),
                ("dwUIContext", wt.DWORD),
                ("pSignatureSettings", ctypes.c_void_p)]

def verify_signature(path):
    try:
        if not os.path.isfile(path): return "Error"
        fi = WINTRUST_FILE_INFO()
        fi.cbStruct = ctypes.sizeof(fi)
        fi.pcwszFilePath = path
        fi.hFile = None
        fi.pgKnownSubject = None
        wd = WINTRUST_DATA()
        wd.cbStruct = ctypes.sizeof(wd)
        wd.dwUIChoice = 2
        wd.fdwRevocationChecks = 0
        wd.dwUnionChoice = 1
        wd.pFile = ctypes.pointer(fi)
        wd.dwStateAction = 0
        wd.dwProvFlags = 0x10
        status = ctypes.windll.wintrust.WinVerifyTrust(
            None, ctypes.byref(WINTRUST_ACTION_GENERIC_VERIFY_V2),
            ctypes.byref(wd))
        if status == 0: return "Valid"
        if status == 0x800B0100: return "Unsigned"
        return "Invalid"
    except Exception: return "Error"

# ----------------------------------------------------------------------------
# Process enumeration
# ----------------------------------------------------------------------------
PROC_PS = r"""
$ErrorActionPreference='SilentlyContinue'
Get-CimInstance Win32_Process | ForEach-Object {
  $pp = (Get-Process -Id $_.ParentProcessId -ErrorAction SilentlyContinue).Name
  [PSCustomObject]@{
    Pid=$_.ProcessId; Name=$_.Name; Path=$_.ExecutablePath;
    Cmd=$_.CommandLine; ParentPid=$_.ParentProcessId; Parent=$pp
  }} | ConvertTo-Json -Depth 3 -Compress
"""

def enumerate_processes():
    out,_ = run_ps(PROC_PS, timeout=30)
    if not out: return []
    try: data = json.loads(out)
    except Exception: return []
    if isinstance(data, dict): data = [data]
    return data

# ----------------------------------------------------------------------------
# Detection scoring
# ----------------------------------------------------------------------------
def score_process(proc):
    score, reasons = 0, []
    name = (proc.get("Name") or "").lower()
    path = (proc.get("Path") or "").lower()
    cmd  = (proc.get("Cmd")  or "")
    lname = name.replace(".exe","")
    if lname in SUSPICIOUS_NAMES:
        score += 40; reasons.append(f"known-suspicious name '{name}'")
    if not path:
        score += 15; reasons.append("no executable path")
    if path and not os.path.isfile(path):
        score += 10; reasons.append("path missing on disk")
    if path and is_protected(path):
        score = max(0, score - 10)
    sig = verify_signature(proc.get("Path") or "") if proc.get("Path") else "Unsigned"
    if sig == "Invalid": score += 25; reasons.append("invalid signature")
    elif sig == "Unsigned": score += 10; reasons.append("unsigned")
    for pat, why in SCRIPT_PATTERNS:
        if pat.lower() in cmd.lower():
            score += 12; reasons.append(why)
    for frag in ("\\appdata\\local\\temp\\","\\windows\\temp\\",
                 "\\downloads\\","\\users\\public\\"):
        if frag in path:
            score += 15; reasons.append(f"from {frag.strip(chr(92))}")
    parent = (proc.get("Parent") or "").lower()
    if name in ("powershell.exe","wscript.exe","cscript.exe","mshta.exe") \
       and parent in ("winword.exe","excel.exe","outlook.exe","acrord32.exe"):
        score += 20; reasons.append(f"{name} spawned by {parent}")
    return min(score,100), reasons

def confidence_label(score):
    if score >= 80: return "High"
    if score >= 50: return "Medium"
    if score >= 25: return "Low"
    return "Info"

def score_file(path):
    score, reasons = 0, []
    try:
        st = os.stat(path)
        if st.st_size > 50*1024*1024:
            return 0, ["too large to inspect"]
    except Exception: return 0, []
    ext = Path(path).suffix.lower()
    if ext not in SCRIPT_EXT: return 0, []
    try:
        if ext in (".py",".pyw",".ps1",".bat",".cmd",".vbs",".js",".hta"):
            with open(path,"r",errors="ignore") as f:
                content = f.read(65536)
            for pat, why in SCRIPT_PATTERNS:
                if pat in content:
                    score += 12; reasons.append(why)
        if ext in (".exe",".dll",".scr"):
            sig = verify_signature(path)
            if sig == "Invalid": score += 30; reasons.append("invalid signature")
            if sig == "Unsigned":
                score += 8; reasons.append("unsigned")
            low = path.lower()
            for frag in ("\\appdata\\local\\temp\\","\\windows\\temp\\",
                         "\\downloads\\","\\users\\public\\"):
                if frag in low:
                    score += 15; reasons.append(f"in {frag.strip(chr(92))}")
    except Exception: pass
    return min(score,100), reasons

# ----------------------------------------------------------------------------
# Startup / tasks
# ----------------------------------------------------------------------------
RUN_KEYS = [
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce",
    r"HKLM\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKLM\Software\Microsoft\Windows\CurrentVersion\RunOnce",
    r"HKLM\Software\Wow6432Node\Microsoft\Windows\CurrentVersion\Run",
]
STARTUP_FOLDERS = [
    os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"),
    os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs\Startup"),
]

def scan_startup():
    findings = []
    for key in RUN_KEYS:
        out,_ = run_ps(
            f"Get-ItemProperty -Path 'Registry::{key}' -ErrorAction SilentlyContinue "
            f"| ConvertTo-Json -Compress")
        if not out: continue
        try: data = json.loads(out)
        except Exception: continue
        if isinstance(data, list): data = data[0] if data else {}
        for name, val in (data or {}).items():
            if name.startswith("PS") or not isinstance(val,str): continue
            score, reasons = 0, []
            low = val.lower()
            for pat, why in SCRIPT_PATTERNS:
                if pat.lower() in low:
                    score += 15; reasons.append(why)
            if "\\temp\\" in low or "\\downloads\\" in low:
                score += 25; reasons.append("started from temp/downloads")
            exe = val.split('"')[1] if val.startswith('"') else val.split(" ")[0]
            if os.path.isfile(exe):
                sig = verify_signature(exe)
                if sig == "Invalid": score += 30; reasons.append("invalid signature")
                if sig == "Unsigned": score += 8; reasons.append("unsigned")
            findings.append({"type":"RegistryRun","name":name,"value":val,
                "path":exe,"score":min(score,100),"reasons":reasons,
                "confidence":confidence_label(score)})
    for folder in STARTUP_FOLDERS:
        if not os.path.isdir(folder): continue
        try:
            for f in os.listdir(folder):
                full = os.path.join(folder,f)
                if not os.path.isfile(full): continue
                sig = verify_signature(full)
                score, reasons = 0, []
                if sig == "Invalid": score = 40; reasons.append("invalid signature")
                elif sig == "Unsigned": score = 15; reasons.append("unsigned startup")
                findings.append({"type":"StartupFolder","name":f,"value":full,
                    "path":full,"score":score,"reasons":reasons,
                    "confidence":confidence_label(score)})
        except Exception: pass
    return findings

def scan_scheduled_tasks():
    out,_ = run_ps(
        "Get-ScheduledTask | ForEach-Object {"
        "  $a = ($_.Actions | ForEach-Object { $_.Execute + ' ' + $_.Arguments }) -join ';';"
        "  [PSCustomObject]@{Name=$_.TaskName; Path=$_.TaskPath; Actions=$a}"
        "} | ConvertTo-Json -Compress")
    results = []
    if not out: return results
    try: data = json.loads(out)
    except Exception: return results
    if isinstance(data, dict): data = [data]
    for t in data:
        actions = (t.get("Actions") or "").lower()
        score, reasons = 0, []
        for pat, why in SCRIPT_PATTERNS:
            if pat.lower() in actions:
                score += 15; reasons.append(why)
        if "\\temp\\" in actions or "\\users\\public\\" in actions:
            score += 20; reasons.append("runs from temp/public")
        if score:
            results.append({"type":"ScheduledTask","name":t.get("Name"),
                "value":actions,"path":actions,"score":min(score,100),
                "reasons":reasons,"confidence":confidence_label(score)})
    return results

# ----------------------------------------------------------------------------
# Quarantine
# ----------------------------------------------------------------------------
def load_quarantine():
    if QDB_FILE.exists():
        try: return json.loads(QDB_FILE.read_text())
        except Exception: pass
    return []

def save_quarantine(data):
    QDB_FILE.write_text(json.dumps(data, indent=2))

def quarantine_file(src, reason, sha):
    if is_protected(src): return False, "Refused: protected system path"
    if not os.path.isfile(src): return False, "File not found"
    qid = f"Q{int(time.time())}_{Path(src).name}"
    dst = QUAR_DIR / qid
    try: shutil.move(src, dst)
    except Exception as e: return False, f"Move failed: {e}"
    db = load_quarantine()
    db.append({"id":qid,"original":src,"quarantine":str(dst),
               "sha256":sha or sha256(str(dst)),"reason":reason,"date":now()})
    save_quarantine(db)
    return True, qid

def restore_quarantine(qid):
    db = load_quarantine()
    for rec in list(db):
        if rec["id"] == qid:
            try: shutil.move(rec["quarantine"], rec["original"])
            except Exception as e: return False, str(e)
            db.remove(rec); save_quarantine(db)
            return True, rec["original"]
    return False, "Not found"

# ----------------------------------------------------------------------------
# Background monitor
# ----------------------------------------------------------------------------
class BackgroundMonitor(threading.Thread):
    def __init__(self, ui_queue):
        super().__init__(daemon=True)
        self.q = ui_queue
        self._stop = threading.Event()
        self.known_pids = set()
        self.watch_dirs = [Path(os.path.expanduser("~"))/"Downloads",
                           Path(os.path.expanduser("~"))/"AppData"/"Local"/"Temp"]
        self.snapshot = {}
    def stop(self): self._stop.set()
    def run(self):
        for p in enumerate_processes():
            try: self.known_pids.add(int(p["Pid"]))
            except Exception: pass
        while not self._stop.is_set():
            try:
                self._check_processes()
                self._check_files()
            except Exception: pass
            self._stop.wait(10)
    def _check_processes(self):
        for p in enumerate_processes():
            try: pid = int(p["Pid"])
            except Exception: continue
            if pid in self.known_pids: continue
            self.known_pids.add(pid)
            score, reasons = score_process(p)
            if score >= 50:
                self.q.put(("bg_threat", {"kind":"Process","name":p.get("Name"),
                    "pid":pid,"path":p.get("Path"),"score":score,
                    "confidence":confidence_label(score),"reasons":reasons,"time":now()}))
    def _check_files(self):
        for d in self.watch_dirs:
            if not d.is_dir(): continue
            try: files = {f.name:f.stat().st_mtime for f in d.iterdir() if f.is_file()}
            except Exception: continue
            prev = self.snapshot.get(str(d), {})
            for name in files:
                if name not in prev and Path(name).suffix.lower() in SCRIPT_EXT:
                    full = d / name
                    score, reasons = score_file(str(full))
                    if score >= 50:
                        self.q.put(("bg_threat", {"kind":"File","name":name,
                            "pid":0,"path":str(full),"score":score,
                            "confidence":confidence_label(score),"reasons":reasons,"time":now()}))
            self.snapshot[str(d)] = files

# ----------------------------------------------------------------------------
# Colors
# ----------------------------------------------------------------------------
C_BG      = "#0d1117"
C_SIDE    = "#161b22"
C_CARD    = "#1c2128"
C_CARD_HI = "#21262d"
C_BORDER  = "#30363d"
C_TEXT    = "#e6edf3"
C_MUTED   = "#8b949e"
C_GREEN   = "#3fb950"
C_RED     = "#f85149"
C_YELLOW  = "#d29922"
C_BLUE    = "#58a6ff"
C_ACCENT  = "#238636"

# ----------------------------------------------------------------------------
# Main Application
# ----------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("960x620")
        self.minsize(880, 560)
        self.configure(bg=C_BG)
        self.ui_queue = queue.Queue()
        self.findings = []
        self.scan_cancel = threading.Event()
        self.monitor = None
        self.tree = None               # set when dashboard is built
        self.dashboard_visible = False # guard against tree access after navigate
        self._build_style()
        self._build_ui()
        self.after(200, self._drain_queue)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # -- Style --
    def _build_style(self):
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except Exception: pass
        s.configure("TFrame", background=C_BG)
        s.configure("Card.TFrame", background=C_CARD)
        s.configure("TLabel", background=C_BG, foreground=C_TEXT,
                    font=("Segoe UI",9))
        s.configure("Card.TLabel", background=C_CARD, foreground=C_TEXT,
                    font=("Segoe UI",9))
        s.configure("H2.TLabel", background=C_BG, foreground=C_GREEN,
                    font=("Segoe UI Semibold",10))
        s.configure("Side.TButton", background=C_SIDE, foreground=C_TEXT,
                    font=("Segoe UI",9), borderwidth=0, padding=(10,7),
                    anchor="w")
        s.map("Side.TButton",
              background=[("active", C_CARD_HI), ("pressed", C_ACCENT)],
              foreground=[("active", C_GREEN)])
        s.configure("Action.TButton", background=C_CARD_HI, foreground=C_TEXT,
                    font=("Segoe UI",8), borderwidth=0, padding=(8,5))
        s.map("Action.TButton", background=[("active", C_BORDER)])
        s.configure("Accent.TButton", background=C_ACCENT, foreground="#ffffff",
                    font=("Segoe UI",8,"bold"), borderwidth=0, padding=(8,5))
        s.map("Accent.TButton", background=[("active", C_GREEN)])
        s.configure("Treeview", background=C_CARD, fieldbackground=C_CARD,
                    foreground=C_TEXT, rowheight=22, borderwidth=0,
                    font=("Segoe UI",8))
        s.configure("Treeview.Heading", background=C_CARD_HI, foreground=C_MUTED,
                    font=("Segoe UI",8,"bold"), borderwidth=0)
        s.map("Treeview.Heading", background=[("active", C_BORDER)])
        s.configure("TProgressbar", background=C_GREEN, troughcolor=C_CARD,
                    borderwidth=0, thickness=4)
        s.configure("TEntry", fieldbackground=C_CARD, foreground=C_TEXT,
                    borderwidth=0)

    # -- Layout --
    def _build_ui(self):
        header = tk.Frame(self, bg=C_SIDE, height=48)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🛡", bg=C_SIDE, fg=C_GREEN,
                 font=("Segoe UI Emoji",16)).pack(side="left", padx=(14,6))
        tk.Label(header, text=APP_TITLE, bg=C_SIDE, fg=C_TEXT,
                 font=("Segoe UI Semibold",12)).pack(side="left")
        self.perm_badge = tk.Label(header, text="", bg=C_SIDE,
                                   font=("Segoe UI",8,"bold"))
        self.perm_badge.pack(side="right", padx=14)
        self._update_perm_badge()

        body = tk.Frame(self, bg=C_BG)
        body.pack(fill="both", expand=True)

        side = tk.Frame(body, bg=C_SIDE, width=168)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self._build_sidebar(side)

        self.content = tk.Frame(body, bg=C_BG)
        self.content.pack(side="left", fill="both", expand=True,
                          padx=10, pady=10)

        footer = tk.Frame(self, bg=C_SIDE, height=22)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer,
                 text="Developed by SHAWN CHOWDHURY   •   "
                      "www.softkeybazar.com  |  www.scitboss.com  |  www.crackybay.com",
                 bg=C_SIDE, fg=C_MUTED,
                 font=("Segoe UI",7)).pack(side="left", padx=10)
        tk.Label(footer, text=f"v{APP_VERSION}", bg=C_SIDE, fg=C_MUTED,
                 font=("Segoe UI",7)).pack(side="right", padx=10)

    def _build_sidebar(self, side):
        tk.Label(side, text="  NAVIGATION", bg=C_SIDE, fg=C_MUTED,
                 font=("Segoe UI",7,"bold"),
                 anchor="w").pack(fill="x", pady=(10,4), padx=6)
        items = [
            ("🏠  Dashboard",       self._show_dashboard),
            ("⚡  Quick Scan",      lambda: self.start_scan("quick")),
            ("🔍  Full Scan",       lambda: self.start_scan("full")),
            ("📁  Custom Folder",   self._custom_scan),
            ("⚙  Process Scan",    lambda: self.start_scan("process")),
            ("📜  Script Scan",     lambda: self.start_scan("script")),
            ("🚀  Startup Scan",    lambda: self.start_scan("startup")),
            ("📅  Task Scan",       lambda: self.start_scan("tasks")),
            ("🛡  Full Audit",      lambda: self.start_scan("audit")),
            ("📦  Quarantine",      self._show_quarantine),
            ("📄  Reports",         self._export_report),
            ("⚙  Settings",         self._show_settings),
            ("ℹ  About",            self._show_about),
        ]
        for label, cmd in items:
            b = ttk.Button(side, text=label, style="Side.TButton", command=cmd)
            b.pack(fill="x", padx=4, pady=1)

    def _update_perm_badge(self):
        if is_admin():
            self.perm_badge.configure(text="● ADMINISTRATOR", fg=C_GREEN)
        else:
            self.perm_badge.configure(text="● STANDARD USER — click to elevate",
                                      fg=C_YELLOW)
            self.perm_badge.bind("<Button-1>", lambda e: self._elevate())

    def _elevate(self):
        if relaunch_as_admin():
            self.destroy()
        else:
            messagebox.showerror("Elevation", "UAC prompt was cancelled.")

    def _clear(self):
        self.tree = None
        self.dashboard_visible = False
        for w in self.content.winfo_children():
            try: w.destroy()
            except Exception: pass

    # -- Dashboard --
    def _show_dashboard(self):
        # If already showing, don't destroy+rebuild — just refresh numbers
        if self.dashboard_visible and self.tree is not None:
            self._refresh_dashboard_counts()
            return
        self._clear()
        self.dashboard_visible = True

        cards = tk.Frame(self.content, bg=C_BG)
        cards.pack(fill="x")
        self.stat_vars = {}
        stats = [
            ("status","Security Status","OK",      C_GREEN),
            ("procs","Processes","0",              C_BLUE),
            ("susp","Suspicious","0",              C_YELLOW),
            ("threats","Confirmed Threats","0",    C_RED),
            ("quar","Quarantined", str(len(load_quarantine())), C_BLUE),
            ("startup","Startup Findings","0",     C_YELLOW),
            ("last","Last Scan","Never",           C_MUTED),
            ("rt","Real-Time","Off",               C_RED),
        ]
        for i, (k, label, val, color) in enumerate(stats):
            card = tk.Frame(cards, bg=C_CARD, highlightthickness=1,
                            highlightbackground=C_BORDER)
            card.grid(row=i//4, column=i%4, padx=4, pady=4, sticky="nsew")
            cards.columnconfigure(i%4, weight=1)
            tk.Frame(card, bg=color, height=2).pack(fill="x")
            inner = tk.Frame(card, bg=C_CARD)
            inner.pack(fill="both", expand=True, padx=10, pady=6)
            tk.Label(inner, text=label, bg=C_CARD, fg=C_MUTED,
                     font=("Segoe UI",8), anchor="w").pack(fill="x")
            v = tk.StringVar(value=val)
            self.stat_vars[k] = v
            tk.Label(inner, textvariable=v, bg=C_CARD, fg=color,
                     font=("Segoe UI Semibold",14), anchor="w").pack(fill="x")

        pf = tk.Frame(self.content, bg=C_BG)
        pf.pack(fill="x", pady=(8,2))
        self.progress = ttk.Progressbar(pf, mode="determinate")
        self.progress.pack(fill="x")
        self.status_var = tk.StringVar(value="Ready — select a scan to begin.")
        tk.Label(self.content, textvariable=self.status_var, bg=C_BG,
                 fg=C_MUTED, font=("Segoe UI",8),
                 anchor="w").pack(fill="x", pady=(2,6))

        tk.Label(self.content, text="DETECTIONS", bg=C_BG, fg=C_GREEN,
                 font=("Segoe UI",8,"bold"), anchor="w").pack(fill="x")
        tree_wrap = tk.Frame(self.content, bg=C_BG)
        tree_wrap.pack(fill="both", expand=True, pady=(2,6))
        cols = ("time","type","name","score","confidence","reason")
        widths = {"time":110,"type":95,"name":160,"score":45,
                  "confidence":75,"reason":280}
        self.tree = ttk.Treeview(tree_wrap, columns=cols, show="headings",
                                 height=8)
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=widths[c],
                             anchor="center" if c in ("score","confidence") else "w")
        vsb = ttk.Scrollbar(tree_wrap, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Pre-populate any findings collected while on another screen
        for f in self.findings:
            self._safe_tree_insert(f)

        act = tk.Frame(self.content, bg=C_BG)
        act.pack(fill="x")
        for text, cmd, style in [
            ("Quarantine",     self._quarantine_selected, "Accent.TButton"),
            ("Stop Process",   self._stop_selected_process, "Action.TButton"),
            ("Toggle Real-Time",self._toggle_monitor, "Action.TButton"),
            ("Export Report",  self._export_report, "Action.TButton"),
            ("Cancel Scan",    self._cancel_scan, "Action.TButton"),
        ]:
            ttk.Button(act, text=text, command=cmd,
                       style=style).pack(side="left", padx=(0,4))

    def _refresh_dashboard_counts(self):
        if not self.stat_vars: return
        try:
            self.stat_vars["last"].set(now())
            self.stat_vars["threats"].set(
                str(sum(1 for f in self.findings if f["score"]>=80)))
            self.stat_vars["susp"].set(
                str(sum(1 for f in self.findings if 25<=f["score"]<80)))
            self.stat_vars["startup"].set(
                str(sum(1 for f in self.findings
                        if f["type"] in ("RegistryRun","StartupFolder","ScheduledTask"))))
            self.stat_vars["quar"].set(str(len(load_quarantine())))
        except Exception:
            pass

    # -- Scans --
    def _cancel_scan(self):
        self.scan_cancel.set()
        try: self.status_var.set("Cancel requested…")
        except Exception: pass

    def _set_scanning(self, on):
        try:
            if on:
                self.progress.configure(mode="indeterminate")
                self.progress.start(15)
            else:
                self.progress.stop()
                self.progress.configure(mode="determinate")
        except Exception:
            pass

    def start_scan(self, kind):
        self.scan_cancel.clear()
        # ensure dashboard exists; do NOT destroy if already shown
        self._show_dashboard()
        self._set_scanning(True)
        try: self.status_var.set(f"Running {kind} scan…")
        except Exception: pass
        threading.Thread(target=self._worker, args=(kind,), daemon=True).start()

    def _custom_scan(self):
        folder = filedialog.askdirectory()
        if folder:
            self.scan_cancel.clear()
            self._show_dashboard()
            self._set_scanning(True)
            try: self.status_var.set(f"Custom scan: {folder}")
            except Exception: pass
            threading.Thread(target=self._worker,
                             args=("custom", folder), daemon=True).start()

    def _worker(self, kind, extra=None):
        try:
            if kind in ("process","quick","audit","full","script","custom"):
                self._do_process_scan(kind, extra)
            if kind in ("startup","audit","full"):
                self._do_startup_scan()
            if kind in ("tasks","audit","full"):
                self._do_task_scan()
            if kind == "script":
                self._do_script_scan(extra)
        except Exception as e:
            self.ui_queue.put(("status", f"Error: {e}"))
        finally:
            self.ui_queue.put(("scan_done", kind))

    def _do_process_scan(self, kind, extra):
        procs = enumerate_processes()
        count = 0
        for p in procs:
            if self.scan_cancel.is_set(): return
            count += 1
            score, reasons = score_process(p)
            if score >= 25:
                self.ui_queue.put(("finding", {
                    "time":now(),"type":"Process",
                    "name":p.get("Name") or "?","path":p.get("Path") or "",
                    "pid":p.get("Pid"),"score":score,
                    "confidence":confidence_label(score),"reasons":reasons,
                    "sha256": sha256(p["Path"]) if p.get("Path") else "",
                    "recommend":"Quarantine" if score>=80 else "Review"}))
            if count % 10 == 0:
                self.ui_queue.put(("progress", count))
        self.ui_queue.put(("procs_done", count))

    def _do_startup_scan(self):
        for f in scan_startup():
            if self.scan_cancel.is_set(): return
            if f["score"] >= 10:
                f["time"] = now(); f["pid"] = None
                f["sha256"] = sha256(f["path"]) if f["path"] and os.path.isfile(f["path"]) else ""
                f["recommend"] = "Review"
                self.ui_queue.put(("finding", f))

    def _do_task_scan(self):
        for f in scan_scheduled_tasks():
            if self.scan_cancel.is_set(): return
            f["time"] = now(); f["pid"] = None; f["sha256"] = ""
            f["recommend"] = "Review"
            self.ui_queue.put(("finding", f))

    def _do_script_scan(self, folder):
        if not folder:
            folder = os.path.expanduser("~")
        for root, dirs, files in os.walk(folder):
            if self.scan_cancel.is_set(): return
            dirs[:] = [d for d in dirs if d.lower() not in
                       ("node_modules",".git","__pycache__","windows","system32")]
            for name in files:
                if Path(name).suffix.lower() not in SCRIPT_EXT: continue
                full = os.path.join(root, name)
                score, reasons = score_file(full)
                if score >= 25:
                    self.ui_queue.put(("finding", {
                        "time":now(),"type":"File","name":name,
                        "path":full,"pid":None,"score":score,
                        "confidence":confidence_label(score),
                        "reasons":reasons,"sha256":sha256(full),
                        "recommend":"Quarantine" if score>=80 else "Review"}))

    # -- Queue --
    def _drain_queue(self):
        try:
            while True:
                evt, data = self.ui_queue.get_nowait()
                try:
                    if evt == "finding":
                        self._add_finding(data)
                    elif evt == "procs_done":
                        if self.stat_vars: self.stat_vars["procs"].set(str(data))
                    elif evt == "status":
                        if self.status_var: self.status_var.set(data)
                    elif evt == "progress":
                        if self.status_var:
                            self.status_var.set(f"Scanned {data} processes…")
                    elif evt == "scan_done":
                        self._set_scanning(False)
                        if self.status_var:
                            self.status_var.set(
                                f"{data} scan complete — {len(self.findings)} findings")
                        self._refresh_dashboard_counts()
                        notify("SCIT-BOSS", f"{data} scan finished")
                    elif evt == "bg_threat":
                        self._add_finding(data)
                        notify("SCIT-BOSS THREAT",
                               f"{data['name']} — {data['confidence']}")
                except Exception as inner:
                    # Never let a single bad event kill the queue loop
                    print(f"[queue] event {evt} failed: {inner}")
        except queue.Empty:
            pass
        self.after(300, self._drain_queue)

    def _safe_tree_insert(self, f):
        if self.tree is None: return
        try:
            self.tree.insert("", "end", values=(
                f.get("time",""), f.get("type",""), f.get("name",""),
                f.get("score",0), f.get("confidence",""),
                "; ".join(f.get("reasons",[]))))
        except Exception:
            pass

    def _add_finding(self, f):
        self.findings.append(f)
        if self.dashboard_visible and self.tree is not None:
            self._safe_tree_insert(f)

    # -- Actions --
    def _selected_finding(self):
        if self.tree is None: return None
        try:
            sel = self.tree.selection()
        except Exception:
            return None
        if not sel: return None
        idx = self.tree.index(sel[0])
        return self.findings[idx] if idx < len(self.findings) else None

    def _quarantine_selected(self):
        f = self._selected_finding()
        if not f or not f.get("path") or not os.path.isfile(f["path"]):
            messagebox.showwarning("Quarantine","No valid file selected."); return
        if is_protected(f["path"]):
            messagebox.showerror("Quarantine","Protected system file. Refused."); return
        if not messagebox.askyesno("Confirm Quarantine",
                f"Quarantine:\n{f['path']}\n\nReason: {'; '.join(f.get('reasons',[]))}"):
            return
        if f.get("pid"):
            try:
                subprocess.run(["taskkill","/PID",str(f["pid"]),"/F"],
                               capture_output=True, timeout=5)
            except Exception: pass
        ok, msg = quarantine_file(f["path"],
                                  "; ".join(f.get("reasons",[])),
                                  f.get("sha256") or "")
        if ok:
            messagebox.showinfo("Quarantine", f"Quarantined as {msg}")
            self._refresh_dashboard_counts()
        else:
            messagebox.showerror("Quarantine", msg)

    def _stop_selected_process(self):
        f = self._selected_finding()
        if not f or not f.get("pid"):
            messagebox.showwarning("Stop","Selected item has no process."); return
        if not messagebox.askyesno("Stop Process",
                f"Force-terminate PID {f['pid']} ({f['name']})?"): return
        try:
            subprocess.run(["taskkill","/PID",str(f["pid"]),"/F"],
                           capture_output=True, timeout=5)
            messagebox.showinfo("Stop","Termination signal sent.")
        except Exception as e:
            messagebox.showerror("Stop", str(e))

    def _toggle_monitor(self):
        if self.monitor and self.monitor.is_alive():
            self.monitor.stop(); self.monitor = None
            try: self.stat_vars["rt"].set("Off")
            except Exception: pass
            try: self.status_var.set("Real-time monitoring OFF")
            except Exception: pass
        else:
            self.monitor = BackgroundMonitor(self.ui_queue)
            self.monitor.start()
            try: self.stat_vars["rt"].set("On")
            except Exception: pass
            try: self.status_var.set("Real-time monitoring ON")
            except Exception: pass

    # -- Quarantine view --
    def _show_quarantine(self):
        self._clear()
        tk.Label(self.content, text="QUARANTINE MANAGER", bg=C_BG, fg=C_GREEN,
                 font=("Segoe UI",9,"bold"), anchor="w").pack(fill="x", pady=(0,6))
        wrap = tk.Frame(self.content, bg=C_BG)
        wrap.pack(fill="both", expand=True)
        cols = ("id","original","date","sha")
        tree = ttk.Treeview(wrap, columns=cols, show="headings", height=12)
        for c in cols:
            tree.heading(c, text=c.title())
            tree.column(c, width=200, anchor="w")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        for r in load_quarantine():
            tree.insert("", "end", values=(r["id"], r["original"], r["date"],
                                           (r["sha256"] or "")[:16]+"…"))
        def restore():
            sel = tree.selection()
            if not sel: return
            qid = tree.item(sel[0],"values")[0]
            ok, msg = restore_quarantine(qid)
            messagebox.showinfo("Restore", msg if ok else f"Failed: {msg}")
            self._show_quarantine()
        def delete_perm():
            sel = tree.selection()
            if not sel: return
            qid = tree.item(sel[0],"values")[0]
            if not messagebox.askyesno("Delete","Permanently delete?"): return
            db = load_quarantine()
            for r in db:
                if r["id"] == qid:
                    try: os.remove(r["quarantine"])
                    except Exception: pass
                    db.remove(r); save_quarantine(db); break
            self._show_quarantine()
        bar = tk.Frame(self.content, bg=C_BG)
        bar.pack(fill="x", pady=6)
        ttk.Button(bar, text="Restore", command=restore,
                   style="Action.TButton").pack(side="left", padx=(0,4))
        ttk.Button(bar, text="Delete Permanently", command=delete_perm,
                   style="Action.TButton").pack(side="left")

    # -- Report --
    def _export_report(self):
        if not self.findings:
            messagebox.showinfo("Report","No findings to export."); return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        txt_path  = LOG_DIR / f"report_{ts}.txt"
        html_path = LOG_DIR / f"report_{ts}.html"
        with open(txt_path,"w",encoding="utf-8") as f:
            f.write(f"{APP_TITLE} — Threat Report {now()}\n{'='*70}\n")
            for i, x in enumerate(self.findings, 1):
                f.write(f"\n[{i}] {x.get('type')} — {x.get('name')}\n")
                for k in ("time","path","pid","sha256","score","confidence","recommend"):
                    f.write(f"  {k:12}: {x.get(k,'')}\n")
                f.write(f"  reasons     : {'; '.join(x.get('reasons',[]))}\n")
        rows = ""
        for x in self.findings:
            color = "#b91c1c" if x.get("score",0)>=80 else \
                    "#b45309" if x.get("score",0)>=50 else "#166534"
            rows += (f"<tr><td>{x.get('time')}</td><td>{x.get('type')}</td>"
                     f"<td>{x.get('name')}</td><td>{x.get('score')}</td>"
                     f"<td style='color:{color}'>{x.get('confidence')}</td>"
                     f"<td>{'; '.join(x.get('reasons',[]))}</td></tr>")
        html_path.write_text(f"""<!doctype html><html><head><meta charset="utf-8">
<title>{APP_TITLE} Report</title><style>
body{{font-family:Segoe UI;background:#0f1419;color:#e6edf3;padding:24px}}
h1{{color:#7ee787}} table{{width:100%;border-collapse:collapse}}
td,th{{border:1px solid #30363d;padding:6px;font-size:12px}}
th{{background:#21262d}}</style></head><body>
<h1>{APP_TITLE} — Threat Report</h1>
<p>Generated {now()}</p>
<table><tr><th>Time</th><th>Type</th><th>Name</th><th>Score</th>
<th>Confidence</th><th>Reasons</th></tr>{rows}</table>
<p style="color:#7ee787">Developed by SHAWN CHOWDHURY —
www.softkeybazar.com | www.scitboss.com | www.crackybay.com</p>
</body></html>""", encoding="utf-8")
        messagebox.showinfo("Report", f"Saved:\n{txt_path}\n{html_path}")

    # -- Settings --
    def _show_settings(self):
        self._clear()
        tk.Label(self.content, text="SETTINGS", bg=C_BG, fg=C_GREEN,
                 font=("Segoe UI",9,"bold"), anchor="w").pack(fill="x", pady=(0,6))
        cfg = {}
        if CFG_FILE.exists():
            try: cfg = json.loads(CFG_FILE.read_text())
            except Exception: pass
        vars = {}
        for name, default in [("quarantine_dir", cfg.get("quarantine_dir", str(QUAR_DIR))),
                              ("exclusions", ",".join(cfg.get("exclusions", [])))]:
            row = tk.Frame(self.content, bg=C_BG)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=name, bg=C_BG, fg=C_TEXT, width=16,
                     anchor="w", font=("Segoe UI",9)).pack(side="left")
            v = tk.StringVar(value=default); vars[name] = v
            ttk.Entry(row, textvariable=v).pack(side="left", fill="x", expand=True)
        def save():
            data = {"quarantine_dir": vars["quarantine_dir"].get(),
                    "exclusions": [x.strip() for x in
                                   vars["exclusions"].get().split(",") if x.strip()]}
            CFG_FILE.write_text(json.dumps(data, indent=2))
            messagebox.showinfo("Settings","Saved.")
        ttk.Button(self.content, text="Save", command=save,
                   style="Accent.TButton").pack(anchor="w", pady=8)

    # -- About --
    def _show_about(self):
        self._clear()
        tk.Label(self.content, text="🛡", bg=C_BG, fg=C_GREEN,
                 font=("Segoe UI Emoji",32)).pack(pady=(6,0))
        tk.Label(self.content, text=APP_TITLE, bg=C_BG, fg=C_TEXT,
                 font=("Segoe UI Semibold",13)).pack()
        tk.Label(self.content, text=f"Version {APP_VERSION}", bg=C_BG,
                 fg=C_MUTED, font=("Segoe UI",8)).pack(pady=(0,10))
        msg = ("DEVELOPED BY:  SHAWN CHOWDHURY\n\n"
               "www.softkeybazar.com\nwww.scitboss.com\nwww.crackybay.com\n\n"
               "─── Limitations ───\n"
               "• Cannot inspect in-memory keyboard hooks (needs kernel/ETW)\n"
               "• No bundled malware signatures — heuristic detection only\n"
               "• Administrator privileges required for full accuracy\n"
               "• Quarantine uses move (not deletion) — fully reversible\n")
        tk.Label(self.content, text=msg, bg=C_BG, fg=C_MUTED, justify="left",
                 font=("Segoe UI",8)).pack()

    # -- Shutdown --
    def _on_close(self):
        if self.monitor:
            try: self.monitor.stop()
            except Exception: pass
        self.destroy()

if __name__ == "__main__":
    App().mainloop()
