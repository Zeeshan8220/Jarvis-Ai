import threading
import time
from config import USER_NAME

_reminders: list[dict] = []
_lock = threading.Lock()


def set_reminder(message: str, minutes: int) -> str:
    entry = {"message": message, "minutes": int(minutes), "cancelled": False}
    with _lock:
        _reminders.append(entry)

    def _fire():
        time.sleep(int(minutes) * 60)
        if not entry["cancelled"]:
            # Import here to avoid circular imports
            from voice import speak
            speak(f"Reminder, {USER_NAME}: {message}")
            with _lock:
                try:
                    _reminders.remove(entry)
                except ValueError:
                    pass

    threading.Thread(target=_fire, daemon=True).start()
    return f"Reminder set — I'll notify you in {minutes} minute(s), {USER_NAME}."


def list_reminders() -> str:
    with _lock:
        active = [r for r in _reminders if not r["cancelled"]]
    if not active:
        return f"No active reminders, {USER_NAME}."
    lines = [f"Active reminders, {USER_NAME}:\n"]
    for i, r in enumerate(active, 1):
        lines.append(f"{i}. '{r['message']}' in {r['minutes']} minute(s)")
    return "\n".join(lines)


def cancel_reminder(message: str) -> str:
    with _lock:
        for r in _reminders:
            if message.lower() in r["message"].lower() and not r["cancelled"]:
                r["cancelled"] = True
                return f"Reminder '{r['message']}' cancelled, {USER_NAME}."
    return f"No matching reminder found for '{message}', {USER_NAME}."
