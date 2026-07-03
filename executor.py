import re
from config import USER_NAME
from brain import get_chat_response

from tools import (
    system_tool, sysinfo_tool, file_tool,
    music_tool, crypto_tool, weather_tool,
    news_tool, gmail_tool, whatsapp_tool,
    browser_tool, reminder_tool,
)
import startup as startup_mod


# ── safe math evaluator ──────────────────────────────────────────────────────
def _safe_eval(expr: str) -> str:
    allowed = re.compile(r'^[\d\s\+\-\*\/\(\)\.\%\*\*]+$')
    if not allowed.match(expr):
        return f"Invalid expression, {USER_NAME}."
    try:
        result = eval(expr, {"__builtins__": {}})  # noqa: S307
        return f"The result is {result}, {USER_NAME}."
    except Exception:
        return f"Could not calculate that, {USER_NAME}."


# ── main router ──────────────────────────────────────────────────────────────
def execute(intent: str, params: dict, ui_signals=None) -> str:
    """
    Route an intent to the correct tool.
    ui_signals: optional object with .minimize() / .show() methods for UI control.
    """
    p = params or {}

    # ── MUSIC ──────────────────────────────────────────────────────────────
    if intent == "play_youtube_music":
        return music_tool.play_youtube_music(p.get("query", "top hits"))

    if intent == "play_local_music":
        return music_tool.play_local_music(p.get("query", ""))

    if intent == "play_spotify":
        return music_tool.play_spotify(p.get("query", ""))

    if intent == "stop_music":
        return music_tool.stop_music()

    if intent == "pause_music":
        return music_tool.pause_music()

    if intent == "next_song":
        return music_tool.stop_music()  # stops current; user can request next

    # ── CRYPTO ─────────────────────────────────────────────────────────────
    if intent == "get_crypto_price":
        return crypto_tool.get_crypto_price(p.get("coin", "bitcoin"))

    if intent == "get_crypto_info":
        return crypto_tool.get_crypto_info(p.get("coin", "bitcoin"))

    if intent == "get_top_cryptos":
        return crypto_tool.get_top_cryptos(int(p.get("limit", 10)))

    if intent == "get_crypto_news":
        return crypto_tool.get_crypto_news(p.get("coin", "bitcoin"))

    if intent == "get_portfolio_value":
        return crypto_tool.get_portfolio_value(p.get("holdings", {}))

    # ── WEATHER ────────────────────────────────────────────────────────────
    if intent == "get_weather":
        return weather_tool.get_weather(p.get("city"))

    if intent == "get_forecast":
        return weather_tool.get_forecast(p.get("city"), int(p.get("days", 3)))

    # ── NEWS ───────────────────────────────────────────────────────────────
    if intent == "get_top_news":
        return news_tool.get_top_news(p.get("category", "general"))

    if intent == "get_news_by_topic":
        return news_tool.get_news_by_topic(p.get("topic", ""))

    if intent == "get_pakistan_news":
        return news_tool.get_pakistan_news()

    # ── COMMUNICATION ──────────────────────────────────────────────────────
    if intent == "send_email":
        return gmail_tool.send_email(
            p.get("to", ""), p.get("subject", ""), p.get("body", "")
        )

    if intent == "send_whatsapp":
        return whatsapp_tool.send_whatsapp_message(
            p.get("contact", ""), p.get("message", "")
        )

    if intent == "call_whatsapp":
        return whatsapp_tool.call_whatsapp(p.get("contact", ""))

    if intent == "open_whatsapp":
        return whatsapp_tool.open_whatsapp()

    if intent == "read_whatsapp_chats":
        return whatsapp_tool.read_whatsapp_chats(
            p.get("contact", ""), int(p.get("count", 5))
        )

    # ── BROWSER ────────────────────────────────────────────────────────────
    if intent == "open_website":
        return browser_tool.open_website(p.get("url", "https://google.com"))

    if intent == "search_google":
        return browser_tool.search_google(p.get("query", ""))

    if intent == "search_youtube":
        return browser_tool.search_youtube(p.get("query", ""))

    # ── SYSTEM ─────────────────────────────────────────────────────────────
    if intent == "open_app":
        return system_tool.open_app(p.get("app_name", ""))

    if intent == "close_app":
        return system_tool.close_app(p.get("app_name", ""))

    if intent == "take_screenshot":
        return system_tool.take_screenshot()

    if intent == "volume_up":
        return system_tool.volume_up()

    if intent == "volume_down":
        return system_tool.volume_down()

    if intent == "mute":
        return system_tool.mute()

    if intent == "switch_window":
        return system_tool.switch_window(p.get("app_name", ""))

    if intent == "get_time":
        return system_tool.get_time()

    if intent == "get_date":
        return system_tool.get_date()

    if intent == "lock_screen":
        return system_tool.lock_screen()

    if intent == "shutdown_pc":
        return system_tool.shutdown_pc()

    if intent == "restart_pc":
        return system_tool.restart_pc()

    # ── FILES ──────────────────────────────────────────────────────────────
    if intent == "open_folder":
        return file_tool.open_folder(p.get("path", "downloads"))

    if intent == "create_file":
        return file_tool.create_file(
            p.get("filename", "new_file.txt"), p.get("location", "desktop")
        )

    if intent == "search_file":
        return file_tool.search_file(p.get("filename", ""))

    if intent == "delete_file":
        return file_tool.delete_file(p.get("filename", ""))

    # ── SYSTEM INFO ────────────────────────────────────────────────────────
    if intent == "get_battery":
        return sysinfo_tool.get_battery()

    if intent == "get_cpu_usage":
        return sysinfo_tool.get_cpu_usage()

    if intent == "get_ram_usage":
        return sysinfo_tool.get_ram_usage()

    if intent == "get_disk_space":
        return sysinfo_tool.get_disk_space()

    if intent == "get_ip_address":
        return sysinfo_tool.get_ip_address()

    if intent == "get_running_apps":
        return sysinfo_tool.get_running_apps()

    # ── JARVIS CONTROL ─────────────────────────────────────────────────────
    if intent == "add_to_startup":
        return startup_mod.add_to_startup()

    if intent == "remove_from_startup":
        return startup_mod.remove_from_startup()

    if intent == "minimize_jarvis":
        if ui_signals:
            ui_signals.minimize()
        return f"Minimizing to system tray, {USER_NAME}."

    if intent == "show_jarvis":
        if ui_signals:
            ui_signals.show()
        return f"I'm right here, {USER_NAME}."

    # ── REMINDERS ──────────────────────────────────────────────────────────
    if intent == "set_reminder":
        return reminder_tool.set_reminder(
            p.get("message", "reminder"), int(p.get("minutes", 5))
        )

    if intent == "list_reminders":
        return reminder_tool.list_reminders()

    if intent == "cancel_reminder":
        return reminder_tool.cancel_reminder(p.get("message", ""))

    # ── GENERAL ────────────────────────────────────────────────────────────
    if intent == "general_chat":
        return get_chat_response(p.get("message", ""))

    if intent == "tell_joke":
        return get_chat_response("Tell me a short, clever joke.")

    if intent == "motivational_quote":
        return get_chat_response("Give me one powerful motivational quote with the author's name.")

    if intent == "calculate":
        return _safe_eval(str(p.get("expression", "0")))

    if intent == "translate":
        return get_chat_response(
            f"Translate this text to {p.get('language', 'Urdu')}: \"{p.get('text', '')}\""
        )

    if intent == "define_word":
        return get_chat_response(
            f"Define the word '{p.get('word', '')}' in simple, clear terms."
        )

    # ── FALLBACK ───────────────────────────────────────────────────────────
    return get_chat_response(str(p.get("message", intent)))
