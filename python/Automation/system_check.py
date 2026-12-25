"""Reads hardware load and looks for optional services with tools that Windows already has. Installs nothing.

    python -m Automation.system_check [label]

A value that Windows does not give is written as null with the reason. Nothing is estimated.
"""
from __future__ import annotations

import ctypes
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time

from Automation import config


def run(*cmd, timeout=40):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, f"{type(exc).__name__}: {exc}"


def cpu(samples=8):
    """System-wide processor load from GetSystemTimes, one value a second."""
    k = ctypes.windll.kernel32
    def times():
        i, kr, u = (ctypes.c_ulonglong() for _ in range(3)); k.GetSystemTimes(ctypes.byref(i), ctypes.byref(kr), ctypes.byref(u)); return i.value, kr.value + u.value
    out, a = [], times()
    for _ in range(samples):
        time.sleep(1); b = times(); d = b[1] - a[1]; out.append(round(100 * (1 - (b[0] - a[0]) / d), 1) if d else None); a = b
    return out


class Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("total", "available", "ptotal", "pavail", "vtotal", "vavail", "x")]


def ram():
    m = Memory(); m.length = ctypes.sizeof(Memory); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return {"load_percent": m.load, "total_gb": round(m.total / 2**30, 1), "available_gb": round(m.available / 2**30, 1)}


def gpu():
    code, out = run("nvidia-smi", "--query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total", "--format=csv,noheader,nounits")
    if code: return {"available": False, "reason": out[:200]}
    v = [x.strip() for x in out.splitlines()[0].split(",")]
    return {"available": True, "name": v[0], "utilisation_percent": float(v[1]), "temperature_c": float(v[2]), "memory_used_mb": float(v[3]), "memory_total_mb": float(v[4])}


def thermal():
    """ACPI thermal zone. This is a board sensor zone that the maker chose, not a named processor core sensor."""
    code, out = run("typeperf", r"\Thermal Zone Information(*)\Temperature", "-sc", "1")
    rows = [l for l in out.splitlines() if l.startswith('"')]
    if len(rows) < 2: return {"available": False, "reason": out[-200:] or f"exit {code}"}
    names, values = ([c.strip('"') for c in r.split('","')] for r in rows[:2])
    z = {n.split("(")[-1].split(")")[0].strip("\\"): round(float(v) - 273.15, 1) for n, v in zip(names[1:], values[1:]) if v.strip().strip('"')}
    return {"available": bool(z), "zones_c": z, "note": "ACPI thermal zones, not processor core sensors"}


def service(name):
    code, out = run("sc", "query", name)
    return "not installed" if code else ("running" if "RUNNING" in out else "installed, not running")


def port(n):
    with socket.socket() as s:
        s.settimeout(1.5); return s.connect_ex(("127.0.0.1", n)) == 0


def main(argv=None) -> int:
    label = " ".join(argv or sys.argv[1:]) or "reading"
    if os.name != "nt":
        print("This command works on Windows only."); return 1
    drive = config.ROOT.resolve().drive + "\\"
    d = shutil.disk_usage(drive); c = cpu()
    code, sv = run("sc", "query", "type=", "service", "state=", "all")
    pg = [l.split(":", 1)[1].strip() for l in sv.splitlines() if l.strip().startswith("SERVICE_NAME") and "postgres" in l.lower()]
    r = {"label": label, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "windows": platform.platform(), "python": sys.version.split()[0],
         "cpu_percent_each_second": c, "cpu_percent_mean": round(sum(x for x in c if x is not None) / len(c), 1), "ram": ram(), "gpu": gpu(), "thermal": thermal(),
         "disk": {"drive": drive, "free_gb": round(d.free / 2**30, 1), "total_gb": round(d.total / 2**30, 1), "used_percent": round(100 * d.used / d.total, 1)},
         "postgresql": {"services": pg, "psql_on_path": bool(shutil.which("psql")), "port_5432_open": port(5432), "connection_variable_set": bool(os.environ.get(config.load()["database_url_env"]))},
         "power_bi_gateway": {"standard": service("PBIEgwService"), "personal_mode_on_path": os.path.exists(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\On-premises data gateway (personal mode)"))}}
    path = config.LOGS / "system_readings.jsonl"
    with open(path, "a", encoding="utf-8") as f: f.write(json.dumps(r) + "\n")
    print(json.dumps(r, indent=1)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
