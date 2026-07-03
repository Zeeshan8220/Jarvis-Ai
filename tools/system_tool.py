import subprocess
import os
import datetime
import pyautogui
import psutil
import pygetwindow as gw
from config import USER_NAME

_APP_MAP = {
    "chrome":           "chrome",
    "google chrome":    "chrome",
    "firefox":          "firefox",
    "notepad":          "notepad",
    "calculator":       "calc",
    "spotify":          "spotify",
    "vlc":              "vlc",
    "vs code":          "code",
    "visual studio code": "code",
    "vscode":           "code",
    "file explorer":    "explorer",
    "explorer":         "explorer",
    "cmd":              "cmd",
    "command prompt":   "cmd",
    "task manager":     "taskmgr",
    "word":             "winword",
    "excel":            "excel",
    "powerpoint":       "powerpnt",
    "discord":          "discord",
    "telegram":         "telegram",
    "zoom":             "zoom",
    "obs":              "obs64",
    "steam":            "steam",
    "paint":            "mspaint",
    "snipping tool":    "snippingtool",
    "settings":         "ms-settings:",
}

_PROC_MAP = {
    "chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "spotify": "Spotify.exe",
    "discord": "Discord.exe",
    "telegram": "Telegram.exe",
    "zoom": "Zoom.exe",
    "vlc": "vlc.exe",
    "obs": "obs64.exe",
    "steam": "steam.exe",
    "notepad": "notepad.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE",
}


def open_app(app_name: str) -> str:
    key = app_name.lower().strip()
    cmd = _APP_MAP.get(key, key)
    try:
        subprocess.Popen(cmd, shell=True)
        return f"Opening {app_name.title()}, {USER_NAME}."
    except Exception as e:
        return f"Could not open {app_name}, {USER_NAME}. {e}"


def close_app(app_name: str) -> str:
    key      = app_name.lower().strip()
    proc_name = _PROC_MAP.get(key, key + ".exe")
    killed   = 0
    for proc in psutil.process_iter(["name"]):
        if proc.info["name"] and proc.info["name"].lower() == proc_name.lower():
            proc.kill()
            killed += 1
    if killed:
        return f"Closed {app_name.title()}, {USER_NAME}."
    return f"No running process found for {app_name}, {USER_NAME}."


def take_screenshot() -> str:
    try:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        ts      = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path    = os.path.join(desktop, f"JARVIS_screenshot_{ts}.png")
        img     = pyautogui.screenshot()
        img.save(path)
        return f"Screenshot saved to Desktop as JARVIS_screenshot_{ts}.png, {USER_NAME}."
    except Exception as e:
        return f"Screenshot failed, {USER_NAME}. {e}"


def get_time() -> str:
    now = datetime.datetime.now()
    return f"It is {now.strftime('%I:%M %p')}, {USER_NAME}."


def get_date() -> str:
    now = datetime.datetime.now()
    return f"Today is {now.strftime('%A, %d %B %Y')}, {USER_NAME}."


def volume_up() -> str:
    for _ in range(5):
        pyautogui.press("volumeup")
    return f"Volume increased, {USER_NAME}."


def volume_down() -> str:
    for _ in range(5):
        pyautogui.press("volumedown")
    return f"Volume decreased, {USER_NAME}."


def mute() -> str:
    pyautogui.press("volumemute")
    return f"Audio muted, {USER_NAME}."


def switch_window(app_name: str) -> str:
    try:
        wins = gw.getWindowsWithTitle(app_name)
        if wins:
            wins[0].activate()
            return f"Switched to {app_name}, {USER_NAME}."
        return f"No window found for {app_name}, {USER_NAME}."
    except Exception as e:
        return f"Could not switch window, {USER_NAME}. {e}"


def lock_screen() -> str:
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        return f"Screen locked, {USER_NAME}."
    except Exception as e:
        return f"Could not lock screen, {USER_NAME}. {e}"


def shutdown_pc() -> str:
    try:
        subprocess.run(["shutdown", "/s", "/t", "10"], check=True)
        return f"System will shut down in 10 seconds, {USER_NAME}."
    except Exception as e:
        return f"Shutdown failed, {USER_NAME}. {e}"


def restart_pc() -> str:
    try:
        subprocess.run(["shutdown", "/r", "/t", "10"], check=True)
        return f"System will restart in 10 seconds, {USER_NAME}."
    except Exception as e:
        return f"Restart failed, {USER_NAME}. {e}"
