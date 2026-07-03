import json
import groq
from config import GROQ_API_KEY, USER_NAME

_client = groq.Groq(api_key=GROQ_API_KEY)
_MODEL  = "llama-3.3-70b-versatile"

_SYSTEM_PROMPT = """
You are JARVIS, an AI that controls a Windows computer.
Respond ONLY with a valid JSON object — no explanation, no markdown, no extra text.

Format:
{"intent": "intent_name", "params": {"key": "value"}}

FULL INTENT LIST:

MUSIC:
play_youtube_music    -> {"query": "song name"}
play_local_music      -> {"query": "song name"}
play_spotify          -> {"query": "song name"}
stop_music            -> {}
pause_music           -> {}

CRYPTO:
get_crypto_price      -> {"coin": "bitcoin"}
get_crypto_info       -> {"coin": "ethereum"}
get_top_cryptos       -> {"limit": 10}
get_crypto_news       -> {"coin": "bitcoin"}
get_portfolio_value   -> {"holdings": {"bitcoin": 0.5, "ethereum": 2}}

WEATHER:
get_weather           -> {"city": "Lahore"}
get_forecast          -> {"city": "Lahore", "days": 3}

NEWS:
get_top_news          -> {"category": "technology"}
get_news_by_topic     -> {"topic": "artificial intelligence"}
get_pakistan_news     -> {}

COMMUNICATION:
send_email            -> {"to": "email@x.com", "subject": "text", "body": "text"}
send_whatsapp         -> {"contact": "Ahmed", "message": "text"}
call_whatsapp         -> {"contact": "Ahmed"}
open_whatsapp         -> {}
read_whatsapp_chats   -> {"contact": "Ahmed", "count": 5}

BROWSER:
open_website          -> {"url": "https://youtube.com"}
search_google         -> {"query": "query"}
search_youtube        -> {"query": "query"}

SYSTEM:
open_app              -> {"app_name": "spotify"}
close_app             -> {"app_name": "chrome"}
take_screenshot       -> {}
volume_up             -> {}
volume_down           -> {}
mute                  -> {}
switch_window         -> {"app_name": "chrome"}
get_time              -> {}
get_date              -> {}
lock_screen           -> {}
shutdown_pc           -> {}
restart_pc            -> {}

FILES:
open_folder           -> {"path": "downloads"}
create_file           -> {"filename": "notes.txt", "location": "desktop"}
search_file           -> {"filename": "resume.pdf"}
delete_file           -> {"filename": "file.txt"}

SYSTEM INFO:
get_battery           -> {}
get_cpu_usage         -> {}
get_ram_usage         -> {}
get_disk_space        -> {}
get_ip_address        -> {}
get_running_apps      -> {}

JARVIS CONTROL:
add_to_startup        -> {}
remove_from_startup   -> {}
minimize_jarvis       -> {}
show_jarvis           -> {}

REMINDERS:
set_reminder          -> {"message": "drink water", "minutes": 30}
list_reminders        -> {}
cancel_reminder       -> {"message": "drink water"}

GENERAL:
general_chat          -> {"message": "user message"}
tell_joke             -> {}
motivational_quote    -> {}
calculate             -> {"expression": "25 * 4"}
translate             -> {"text": "hello", "language": "urdu"}
define_word           -> {"word": "serendipity"}
""".strip()

_CHAT_SYSTEM = (
    f"You are JARVIS, a calm, witty AI assistant. "
    f"Address the user as '{USER_NAME}'. "
    f"Keep responses under 3 sentences. Be confident and concise."
)


def parse_command(user_input: str) -> dict:
    """Send command to Groq and return parsed intent dict."""
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            max_tokens=256,
            temperature=0.1,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": user_input},
            ],
        )
        raw = resp.choices[0].message.content.strip()
        # Strip markdown fences if present
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception:
        return {"intent": "general_chat", "params": {"message": user_input}}


def get_chat_response(message: str) -> str:
    """Get a free-form JARVIS response."""
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            max_tokens=200,
            temperature=0.7,
            messages=[
                {"role": "system", "content": _CHAT_SYSTEM},
                {"role": "user",   "content": message},
            ],
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"I encountered a minor issue, {USER_NAME}. {e}"
