import urllib.parse
import threading
from config import USER_NAME


def _get_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from config import CHROME_DRIVER_PATH
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-notifications")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    try:
        from selenium.webdriver.chrome.service import Service
        svc = Service(CHROME_DRIVER_PATH)
        return webdriver.Chrome(service=svc, options=opts)
    except Exception:
        return webdriver.Chrome(options=opts)


def open_website(url: str) -> str:
    if not url.startswith("http"):
        url = "https://" + url

    def _run():
        try:
            driver = _get_driver()
            driver.get(url)
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Opening {url}, {USER_NAME}."


def search_google(query: str) -> str:
    url = "https://www.google.com/search?q=" + urllib.parse.quote(query)

    def _run():
        try:
            driver = _get_driver()
            driver.get(url)
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Searching Google for '{query}', {USER_NAME}."


def search_youtube(query: str) -> str:
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)

    def _run():
        try:
            driver = _get_driver()
            driver.get(url)
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Searching YouTube for '{query}', {USER_NAME}."
