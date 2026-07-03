import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY        = os.getenv("GROQ_API_KEY", "")
EMAIL_ADDRESS       = os.getenv("EMAIL_ADDRESS", "")
EMAIL_PASSWORD      = os.getenv("EMAIL_PASSWORD", "")
USER_NAME           = os.getenv("USER_NAME", "Sir")
CHROME_DRIVER_PATH  = os.getenv("CHROME_DRIVER_PATH", "chromedriver.exe")
NEWS_API_KEY        = os.getenv("NEWS_API_KEY", "")
DEFAULT_CITY        = os.getenv("DEFAULT_CITY", "Lahore")
