import sys
import os
from config import USER_NAME

_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
_REG_KEY  = "JARVIS_AI"


def add_to_startup() -> str:
    try:
        import winreg
        exe  = sys.executable
        script = os.path.abspath("main.py")
        value  = f'"{exe}" "{script}"'
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, _REG_PATH,
            0, winreg.KEY_SET_VALUE
        )
        winreg.SetValueEx(key, _REG_KEY, 0, winreg.REG_SZ, value)
        winreg.CloseKey(key)
        return f"JARVIS added to Windows startup, {USER_NAME}. I'll be ready on every boot."
    except Exception as e:
        return f"Could not add to startup, {USER_NAME}. {e}"


def remove_from_startup() -> str:
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, _REG_PATH,
            0, winreg.KEY_SET_VALUE
        )
        winreg.DeleteValue(key, _REG_KEY)
        winreg.CloseKey(key)
        return f"JARVIS removed from Windows startup, {USER_NAME}."
    except FileNotFoundError:
        return f"JARVIS was not in startup, {USER_NAME}."
    except Exception as e:
        return f"Could not remove from startup, {USER_NAME}. {e}"


def is_in_startup() -> bool:
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, _REG_PATH,
            0, winreg.KEY_READ
        )
        winreg.QueryValueEx(key, _REG_KEY)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False
