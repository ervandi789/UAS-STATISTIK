"""Mencatat spesifikasi hardware/software komputer uji ke spesifikasi.md."""
import os
import platform
import subprocess
import sys
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import psutil

LIBS = ["flask", "waitress", "fastapi", "uvicorn", "locust", "psutil"]


def _run(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        return out or None
    except (OSError, subprocess.TimeoutExpired):
        return None


def cpu_name():
    name = None
    if sys.platform == "win32":
        name = _run(["powershell", "-NoProfile", "-Command",
                     "(Get-CimInstance Win32_Processor).Name"])
    elif sys.platform == "darwin":
        name = _run(["sysctl", "-n", "machdep.cpu.brand_string"])
    else:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                name = line.split(":", 1)[1].strip()
                break
    return name or platform.processor() or "isi manual"


def storage_type():
    out = None
    if sys.platform == "win32":
        out = _run(["powershell", "-NoProfile", "-Command",
                    "Get-PhysicalDisk | ForEach-Object { $_.FriendlyName + ' (' + $_.MediaType + ')' }"])
    elif sys.platform.startswith("linux"):
        out = _run(["lsblk", "-d", "-o", "NAME,ROTA,SIZE"])  # ROTA 0 = SSD, 1 = HDD
    return out.replace("\n", "; ") if out else "isi manual (SSD/HDD)"


def specs():
    data = {
        "Waktu pencatatan": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Model CPU": cpu_name(),
        "Core fisik / logis": f"{psutil.cpu_count(logical=False)} / {os.cpu_count()}",
        "Kapasitas RAM": f"{psutil.virtual_memory().total / 1024**3:.1f} GiB",
        "Penyimpanan": storage_type(),
        "Sistem operasi": platform.platform(),
        "Python": platform.python_version(),
    }
    for lib in LIBS:
        try:
            data[lib] = version(lib)
        except PackageNotFoundError:
            data[lib] = "belum terpasang"
    return data


def write_specs(path="spesifikasi.md"):
    rows = "\n".join(f"| {k} | {v} |" for k, v in specs().items())
    Path(path).write_text(f"| Komponen | Spesifikasi |\n|---|---|\n{rows}\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print(Path(write_specs()).read_text(encoding="utf-8"))
