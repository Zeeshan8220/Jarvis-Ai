import os
import glob
import threading
import time
from config import USER_NAME

# ── pygame mixer (lazy init) ─────────────────────────────────────────────────
_mixer_ready = False
_current_file = None

def _init_mixer():
    global _mixer_ready
    if not _mixer_ready:
        try:
            import pygame
            pygame.mixer.init()
            _mixer_ready = True
        except Exception:
            pass

# ── Selenium helper ──────────────────────────────────────────────────────────
def _get_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from config import CHROME_DRIVER_PATH
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument("--disable-notifications")
    try:
        from selenium.webdriver.chrome.service import Service
        svc = Service(CHROME_DRIVER_PATH)
        return webdriver.Chrome(service=svc, options=opts)
    except Exception:
        return webdriver.Chrome(options=opts)


def play_youtube_music(query: str) -> str:
    def _run():
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import urllib.parse
        try:
            driver = _get_driver()
            url    = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
            driver.get(url)
            wait = WebDriverWait(driver, 15)
            # Click first video result
            first = wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "ytd-video-renderer #video-title")
            ))
            first.click()
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Playing '{query}' on YouTube, {USER_NAME}."


def play_local_music(query: str) -> str:
    _init_mixer()
    home = os.path.expanduser("~")
    search_dirs = [
        os.path.join(home, "Music"),
        os.path.join(home, "Desktop"),
        os.path.join(home, "Downloads"),
    ]
    candidates = []
    for d in search_dirs:
        for ext in ("*.mp3", "*.mp4", "*.wav", "*.flac", "*.ogg"):
            candidates.extend(glob.glob(os.path.join(d, "**", ext), recursive=True))

    if not candidates:
        return play_youtube_music(query)

    q_lower = query.lower()
    best = None
    for path in candidates:
        name = os.path.basename(path).lower()
        if q_lower in name:
            best = path
            break
    if not best:
        best = candidates[0]

    try:
        import pygame
        pygame.mixer.music.load(best)
        pygame.mixer.music.play()
        global _current_file
        _current_file = best
        return f"Playing '{os.path.basename(best)}' locally, {USER_NAME}."
    except Exception:
        return play_youtube_music(query)


def play_spotify(query: str) -> str:
    def _run():
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import urllib.parse
        try:
            driver = _get_driver()
            driver.get("https://open.spotify.com/search/" + urllib.parse.quote(query))
            time.sleep(4)
            results = driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            if results:
                results[0].click()
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Searching Spotify for '{query}', {USER_NAME}."


def stop_music() -> str:
    _init_mixer()
    try:
        import pygame
        pygame.mixer.music.stop()
    except Exception:
        pass
    return f"Music stopped, {USER_NAME}."


def pause_music() -> str:
    _init_mixer()
    try:
        import pygame
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
            return f"Music paused, {USER_NAME}."
        else:
            pygame.mixer.music.unpause()
            return f"Music resumed, {USER_NAME}."
    except Exception:
        return f"Could not control playback, {USER_NAME}."
