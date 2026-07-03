import io
import wave
import threading
import queue
import speech_recognition as sr
from config import USER_NAME, GROQ_API_KEY

# ── TTS — runs entirely in its own background thread with COM initialized ──
_tts_queue = queue.Queue()
_tts_thread_started = False

def _tts_worker():
    """Dedicated thread for TTS. Initializes pyttsx3 + COM here."""
    import pythoncom
    pythoncom.CoInitialize()
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty("rate", 170)
    voices = engine.getProperty("voices")
    for v in voices:
        if "english" in v.name.lower():
            engine.setProperty("voice", v.id)
            break

    while True:
        item = _tts_queue.get()
        if item is None:
            break
        text, on_done = item
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
        finally:
            if on_done:
                on_done()
        _tts_queue.task_done()
    engine.stop()
    pythoncom.CoUninitialize()

def _ensure_tts_thread():
    global _tts_thread_started
    if not _tts_thread_started:
        _tts_thread_started = True
        t = threading.Thread(target=_tts_worker, daemon=True)
        t.start()

def speak(text: str, on_done=None):
    """Speak text in background. Never blocks the UI."""
    _ensure_tts_thread()
    _tts_queue.put((text, on_done))


# ── Audio recognition via Groq Whisper ─────────────────────────────────────
def _audio_to_wav_bytes(audio_data: sr.AudioData) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(audio_data.sample_width)
        wf.setframerate(audio_data.sample_rate)
        wf.writeframes(audio_data.get_raw_data())
    return buf.getvalue()


def recognize_groq(audio: sr.AudioData) -> str | None:
    if not GROQ_API_KEY:
        return None
    try:
        import requests
        wav_bytes = _audio_to_wav_bytes(audio)
        resp = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            files={"file": ("audio.wav", wav_bytes, "audio/wav")},
            data={"model": "whisper-large-v3", "language": "en"},
            timeout=15
        )
        if resp.status_code == 200:
            return resp.json().get("text", "").strip().lower()
        return None
    except Exception:
        return None


def _recognize_best(audio: sr.AudioData) -> str | None:
    text = recognize_groq(audio)
    if text:
        return text
    try:
        return sr.Recognizer().recognize_google(audio).strip().lower()
    except Exception:
        return None


def listen(timeout: int = 5, phrase_limit: int = 10) -> str | None:
    r = sr.Recognizer()
    r.pause_threshold = 0.8
    r.energy_threshold = 300
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.4)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        return _recognize_best(audio)
    except sr.WaitTimeoutError:
        return None
    except Exception:
        return None
