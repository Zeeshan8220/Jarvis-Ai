# J.A.R.V.I.S. — AI Desktop Assistant

**Just A Rather Very Intelligent System**  
Always-on, voice-controlled, futuristic AI assistant for Windows.

---

## Features

- Always listening — say **"Hey JARVIS"** anytime, even when minimized
- Futuristic dark UI with animated voice visualizer
- Lives in system tray — starts with Windows automatically
- Crypto prices (BTC, ETH, SOL and more) in USD + PKR
- Weather forecasts, latest news, Pakistan news
- Send Gmail, WhatsApp messages, WhatsApp calls
- Play music on YouTube, Spotify, or local files
- Full PC control — apps, files, volume, screenshots
- System info — battery, CPU, RAM, disk, IP
- Reminders, calculations, translations, jokes and more

---

## Requirements

- Windows 10 / 11
- Python 3.10+
- Google Chrome browser installed
- Microphone

---

## Installation

```bash
# 1. Clone or download this project
cd jarvis

# 2. Install dependencies
pip install -r requirements.txt

# Note: If pyaudio fails on Windows:
pip install pipwin
pipwin install pyaudio
```

---

## API Keys (all free)

| Key | Where to get |
|-----|-------------|
| `GROQ_API_KEY` | https://console.groq.com — free, no credit card |
| `OPENWEATHER_API_KEY` | https://openweathermap.org/api — free 1000 calls/day |
| `NEWS_API_KEY` | https://newsapi.org — free 100 calls/day |
| CoinGecko | No key needed |

---

## Gmail Setup

1. Enable 2-Factor Authentication on your Google account
2. Go to: Google Account → Security → App Passwords
3. Create a new App Password for "Mail"
4. Copy the 16-character password into `.env` as `EMAIL_PASSWORD`
5. **Do NOT use your regular Gmail password — it will not work**

---

## ChromeDriver Setup

1. Open Chrome and go to `chrome://version`
2. Note your Chrome version (e.g., 120.x.x.x)
3. Download matching ChromeDriver from: https://chromedriver.chromium.org/downloads
4. Place `chromedriver.exe` in the `jarvis/` folder
5. Set `CHROME_DRIVER_PATH=chromedriver.exe` in `.env`

---

## Configuration

Copy `.env.example` to `.env` and fill in your values:

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
EMAIL_ADDRESS=your_gmail@gmail.com
EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
USER_NAME=Sir
CHROME_DRIVER_PATH=chromedriver.exe
OPENWEATHER_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx
NEWS_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DEFAULT_CITY=Lahore
```

---

## Run

```bash
python main.py
```

JARVIS will:
1. Open the futuristic desktop UI (bottom-right corner)
2. Register itself to run on Windows startup
3. Start listening for "Hey JARVIS"
4. Greet you and show live info cards

---

## Usage Examples

### Music
```
Hey JARVIS, play Tere Bin on YouTube
Hey JARVIS, play some lofi music
Hey JARVIS, play Atif Aslam songs
Hey JARVIS, stop the music
Hey JARVIS, pause
```

### Crypto
```
Hey JARVIS, Bitcoin ka rate kya hai?
Hey JARVIS, tell me about Ethereum
Hey JARVIS, show top 10 cryptocurrencies
Hey JARVIS, get Bitcoin news
Hey JARVIS, Solana price batao
```

### Weather
```
Hey JARVIS, what's the weather in Lahore?
Hey JARVIS, 3 day forecast for Karachi
Hey JARVIS, Islamabad mein mausam kaisa hai?
```

### News
```
Hey JARVIS, latest technology news
Hey JARVIS, Pakistan ki news batao
Hey JARVIS, AI ke baare mein news do
```

### Communication
```
Hey JARVIS, WhatsApp Ahmed that I'm on my way
Hey JARVIS, call Sara on WhatsApp
Hey JARVIS, email hr@company.com subject Interview body I confirm my slot
```

### System Control
```
Hey JARVIS, open Spotify
Hey JARVIS, take a screenshot
Hey JARVIS, lock the screen
Hey JARVIS, close Chrome
Hey JARVIS, volume up
Hey JARVIS, what time is it?
```

### System Info
```
Hey JARVIS, battery kitni hai?
Hey JARVIS, CPU usage batao
Hey JARVIS, RAM usage check karo
Hey JARVIS, disk space kitna bacha hai?
Hey JARVIS, what is my IP address?
```

### Files
```
Hey JARVIS, open Downloads folder
Hey JARVIS, create a file notes.txt on desktop
Hey JARVIS, search for resume.pdf
```

### Reminders
```
Hey JARVIS, remind me to drink water in 30 minutes
Hey JARVIS, what reminders do I have?
Hey JARVIS, cancel drink water reminder
```

### General
```
Hey JARVIS, tell me a joke
Hey JARVIS, give me a motivational quote
Hey JARVIS, what is 245 multiplied by 12?
Hey JARVIS, translate hello to Urdu
Hey JARVIS, define the word serendipity
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `pyaudio` install fails | `pip install pipwin` then `pipwin install pyaudio` |
| ChromeDriver error | Make sure version matches Chrome browser exactly |
| Gmail auth error | Use App Password (not regular password) |
| WhatsApp not working | First run will show QR code — scan with phone |
| Groq API error | Check `GROQ_API_KEY` in `.env` |
| No microphone detected | Check mic in Windows Sound Settings |
| UI not showing | Check if it's in system tray (bottom-right taskbar) |
| Speech not recognized | Speak clearly, check mic volume in Windows settings |

---

## Project Structure

```
jarvis/
├── main.py          Entry point
├── app.py           PyQt6 UI + system tray + hotword listener
├── brain.py         Groq AI intent parser
├── executor.py      Routes intents to tools
├── voice.py         Speech recognition + TTS
├── startup.py       Windows startup registration
├── config.py        Environment variable loader
├── .env             Your API keys (never share this)
├── requirements.txt
└── tools/
    ├── system_tool.py    App control, screenshots, volume
    ├── sysinfo_tool.py   Battery, CPU, RAM, disk, IP
    ├── browser_tool.py   Chrome/Selenium browser control
    ├── gmail_tool.py     Send emails via Gmail
    ├── whatsapp_tool.py  WhatsApp Web automation
    ├── file_tool.py      File create/search/delete
    ├── music_tool.py     YouTube, Spotify, local music
    ├── crypto_tool.py    CoinGecko crypto data
    ├── weather_tool.py   OpenWeatherMap weather
    ├── news_tool.py      NewsAPI headlines
    └── reminder_tool.py  Background reminders
```

---

*Built with Python, PyQt6, Groq AI, and too much caffeine.*
