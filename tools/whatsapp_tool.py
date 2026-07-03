import time
import threading
import subprocess
import os
from config import USER_NAME


def _get_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from config import CHROME_DRIVER_PATH
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-notifications")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    import os as _os
    profile = _os.path.join(_os.path.expanduser("~"), ".jarvis_whatsapp_profile")
    opts.add_argument(f"--user-data-dir={profile}")
    try:
        from selenium.webdriver.chrome.service import Service
        svc = Service(CHROME_DRIVER_PATH)
        return webdriver.Chrome(service=svc, options=opts)
    except Exception:
        return webdriver.Chrome(options=opts)


def _open_contact(driver, contact_name: str) -> bool:
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.keys import Keys

    wait = WebDriverWait(driver, 30)
    search_box = wait.until(EC.presence_of_element_located(
        (By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')
    ))
    search_box.click()
    time.sleep(0.5)
    search_box.send_keys(contact_name)
    time.sleep(2)
    contacts = driver.find_elements(By.XPATH, '//span[@title]')
    for c in contacts:
        if contact_name.lower() in c.get_attribute("title").lower():
            c.click()
            time.sleep(1)
            return True
    return False


def open_whatsapp() -> str:
    """Open WhatsApp Desktop app (not browser web)."""
    try:
        local = os.environ.get("LOCALAPPDATA", "")
        paths = [
            os.path.join(local, "WhatsApp", "WhatsApp.exe"),
            os.path.join(local, "Programs", "WhatsApp", "WhatsApp.exe"),
        ]
        for path in paths:
            if os.path.exists(path):
                subprocess.Popen([path])
                return f"Opening WhatsApp Desktop, {USER_NAME}."
        # fallback: use protocol (no terminal window)
        os.startfile("whatsapp://")
        return f"Opening WhatsApp, {USER_NAME}."
    except Exception as e:
        return f"Could not open WhatsApp, {USER_NAME}. {e}"


def send_whatsapp_message(contact_name: str, message: str) -> str:
    def _run():
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        try:
            driver = _get_driver()
            driver.get("https://web.whatsapp.com")
            time.sleep(5)
            if not _open_contact(driver, contact_name):
                return
            msg_box = driver.find_element(
                By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'
            )
            msg_box.click()
            msg_box.send_keys(message)
            msg_box.send_keys(Keys.ENTER)
            time.sleep(2)
            driver.quit()
        except Exception:
            try:
                driver.quit()
            except Exception:
                pass
    threading.Thread(target=_run, daemon=True).start()
    return f"Sending WhatsApp message to {contact_name}, {USER_NAME}."


def call_whatsapp(contact_name: str) -> str:
    """Make a WhatsApp Desktop call."""
    try:
        # Use os.startfile to open protocol URI without terminal window
        os.startfile(f"whatsapp://call?number={contact_name}")
        return f"Calling {contact_name} on WhatsApp, {USER_NAME}."
    except Exception as e:
        return f"Could not call {contact_name}, {USER_NAME}. {e}"


def read_whatsapp_chats(contact_name: str, count: int = 5) -> str:
    """Read recent messages from a WhatsApp contact via Web."""
    def _run():
        import json
        result = []
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC

            driver = _get_driver()
            driver.get("https://web.whatsapp.com")
            time.sleep(5)
            if not _open_contact(driver, contact_name):
                return

            wait = WebDriverWait(driver, 10)
            messages = wait.until(EC.presence_of_all_elements_located(
                (By.XPATH, '//div[contains(@class, "message-in") or contains(@class, "message-out")]')
            ))
            for msg in messages[-count:]:
                try:
                    text = msg.find_element(By.XPATH, './/span[@dir="ltr"]').text
                    result.append(text)
                except Exception:
                    pass
            driver.quit()
        except Exception:
            try:
                driver.quit()
            except Exception:
                pass
        return result

    results = []
    thread = threading.Thread(target=lambda: results.extend(_run() or []), daemon=True)
    thread.start()
    thread.join(timeout=30)
    if not results:
        return f"Could not read chats or no recent messages from {contact_name}, {USER_NAME}."
    lines = [f"Recent chats with {contact_name}, {USER_NAME}:\n"]
    for i, msg in enumerate(results, 1):
        lines.append(f"{i}. {msg}")
    return "\n".join(lines)
