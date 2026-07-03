import psutil
import platform
import socket
import requests
from config import USER_NAME


def get_battery() -> str:
    try:
        b = psutil.sensors_battery()
        if b is None:
            return f"No battery detected — you are on a desktop, {USER_NAME}."
        pct     = b.percent
        charging = "charging" if b.power_plugged else "not charging"
        if b.power_plugged:
            remaining = "plugged in"
        else:
            secs = b.secsleft
            if secs == psutil.POWER_TIME_UNLIMITED or secs < 0:
                remaining = "calculating…"
            else:
                h, m = divmod(secs // 60, 60)
                remaining = f"{h}h {m}m remaining"
        return f"Battery is at {pct:.0f}%, {charging}, {remaining}, {USER_NAME}."
    except Exception as e:
        return f"Could not read battery info, {USER_NAME}. {e}"


def get_cpu_usage() -> str:
    try:
        usage = psutil.cpu_percent(interval=1)
        cores = psutil.cpu_count(logical=True)
        name  = platform.processor() or "Unknown CPU"
        return (
            f"CPU usage is {usage:.1f}% across {cores} logical cores. "
            f"Processor: {name}, {USER_NAME}."
        )
    except Exception as e:
        return f"Could not read CPU info, {USER_NAME}. {e}"


def get_ram_usage() -> str:
    try:
        vm    = psutil.virtual_memory()
        total = vm.total / (1024 ** 3)
        used  = vm.used  / (1024 ** 3)
        free  = vm.available / (1024 ** 3)
        pct   = vm.percent
        return (
            f"RAM: {used:.1f} GB used of {total:.1f} GB total "
            f"({pct:.0f}% used, {free:.1f} GB free), {USER_NAME}."
        )
    except Exception as e:
        return f"Could not read RAM info, {USER_NAME}. {e}"


def get_disk_space() -> str:
    try:
        d     = psutil.disk_usage("C:/")
        total = d.total / (1024 ** 3)
        used  = d.used  / (1024 ** 3)
        free  = d.free  / (1024 ** 3)
        pct   = d.percent
        return (
            f"Drive C: {used:.1f} GB used of {total:.1f} GB "
            f"({free:.1f} GB free, {pct:.0f}% used), {USER_NAME}."
        )
    except Exception as e:
        return f"Could not read disk info, {USER_NAME}. {e}"


def get_ip_address() -> str:
    try:
        local_ip = socket.gethostbyname(socket.gethostname())
        try:
            public_ip = requests.get("https://api.ipify.org", timeout=5).text.strip()
        except Exception:
            public_ip = "unavailable"
        return (
            f"Local IP: {local_ip} | Public IP: {public_ip}, {USER_NAME}."
        )
    except Exception as e:
        return f"Could not retrieve IP address, {USER_NAME}. {e}"


def get_running_apps() -> str:
    try:
        procs = []
        for p in psutil.process_iter(["name", "cpu_percent", "memory_percent"]):
            try:
                procs.append(p.info)
            except Exception:
                pass
        top = sorted(procs, key=lambda x: x.get("cpu_percent", 0), reverse=True)[:10]
        lines = [f"Top 10 running processes by CPU, {USER_NAME}:\n"]
        for i, p in enumerate(top, 1):
            lines.append(
                f"{i:>2}. {p['name']:<30} CPU {p.get('cpu_percent', 0):.1f}%  "
                f"RAM {p.get('memory_percent', 0):.1f}%"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Could not list processes, {USER_NAME}. {e}"
