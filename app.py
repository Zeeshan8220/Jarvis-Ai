"""
app.py — JARVIS Desktop UI
Futuristic always-on assistant window with system tray, animated visualizer,
chat bubbles, info cards, and voice/text input.
"""

import sys
import math
import datetime
import threading

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QScrollArea, QFrame,
    QSystemTrayIcon, QMenu, QGraphicsDropShadowEffect,
)
from PyQt6.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation,
    QEasingCurve, QPoint, QSize, QRect,
)
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QFontDatabase,
    QIcon, QPixmap, QLinearGradient, QRadialGradient,
)

from config import USER_NAME
import startup as startup_mod


# ═══════════════════════════════════════════════════════════════════════════════
#  PALETTE
# ═══════════════════════════════════════════════════════════════════════════════
C_BG        = "#0a0e1a"
C_CARD      = "#0d1526"
C_BORDER    = "#1a3a5c"
C_CYAN      = "#00d4ff"
C_BLUE      = "#0066ff"
C_TEXT      = "#e0f4ff"
C_MUTED     = "#4a9ebb"
C_ORANGE    = "#ff6600"
C_GREEN     = "#00ff88"
C_RED       = "#ff3355"
C_DARK_CYAN = "#004466"


# ═══════════════════════════════════════════════════════════════════════════════
#  VOICE VISUALIZER WIDGET
# ═══════════════════════════════════════════════════════════════════════════════
class VoiceVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self._state  = "standby"   # standby | listening | speaking | processing
        self._phase  = 0.0
        self._rings  = []          # animated rings [(radius, alpha)]

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(30)      # ~33 fps

    def set_state(self, state: str):
        self._state = state
        self._rings.clear()

    def _tick(self):
        self._phase = (self._phase + 0.05) % (2 * math.pi)

        if self._state == "listening":
            if len(self._rings) < 4 and len(self._rings) == int(self._phase / 1.5) % 5:
                self._rings.append([0, 255])
            for r in self._rings:
                r[0] += 1.5
                r[1] = max(0, r[1] - 5)
            self._rings = [r for r in self._rings if r[1] > 0]

        elif self._state == "speaking":
            if len(self._rings) < 3:
                self._rings.append([0, 200])
            for r in self._rings:
                r[0] += 2
                r[1] = max(0, r[1] - 8)
            self._rings = [r for r in self._rings if r[1] > 0]

        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h  = self.width(), self.height()
        cx, cy = w // 2, h // 2

        # ── animated rings ──────────────────────────────────────────────
        for ring in self._rings:
            radius, alpha = ring
            pen = QPen(QColor(0, 212, 255, alpha))
            pen.setWidth(2)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(cx - radius, cy - radius, radius * 2, radius * 2)

        # ── center glow ─────────────────────────────────────────────────
        pulse = 0.85 + 0.15 * math.sin(self._phase * (
            3 if self._state == "listening" else
            5 if self._state == "speaking"  else 1
        ))
        r = int(28 * pulse)

        grad = QRadialGradient(cx, cy, r)
        if self._state == "listening":
            grad.setColorAt(0, QColor(0, 212, 255, 220))
            grad.setColorAt(0.5, QColor(0, 100, 200, 120))
        elif self._state == "speaking":
            grad.setColorAt(0, QColor(0, 255, 136, 220))
            grad.setColorAt(0.5, QColor(0, 150, 80, 120))
        elif self._state == "processing":
            grad.setColorAt(0, QColor(255, 102, 0, 220))
            grad.setColorAt(0.5, QColor(180, 60, 0, 120))
        else:
            grad.setColorAt(0, QColor(0, 150, 200, 160))
            grad.setColorAt(0.5, QColor(0, 80, 130, 80))
        grad.setColorAt(1, QColor(0, 0, 0, 0))

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        # ── outer static ring ────────────────────────────────────────────
        pen = QPen(QColor(0, 212, 255, 60))
        pen.setWidth(1)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(cx - 45, cy - 45, 90, 90)

        p.end()


# ═══════════════════════════════════════════════════════════════════════════════
#  BACKGROUND COMMAND WORKER THREAD
# ═══════════════════════════════════════════════════════════════════════════════
class CommandWorker(QThread):
    result_ready = pyqtSignal(str)

    def __init__(self, command: str, ui_signals=None):
        super().__init__()
        self._command    = command
        self._ui_signals = ui_signals

    def run(self):
        try:
            from brain    import parse_command
            from executor import execute
            parsed = parse_command(self._command)
            intent = parsed.get("intent", "general_chat")
            params = parsed.get("params", {})
            result = execute(intent, params, self._ui_signals)
            self.result_ready.emit(result)
        except Exception as e:
            self.result_ready.emit(f"I encountered an issue, {USER_NAME}. {e}")


# ═══════════════════════════════════════════════════════════════════════════════
#  HOTWORD LISTENER THREAD
# ═══════════════════════════════════════════════════════════════════════════════
class HotwordListener(QThread):
    hotword_detected  = pyqtSignal()
    command_received  = pyqtSignal(str)
    listen_timeout    = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._running = True

    def run(self):
        import speech_recognition as sr
        from voice import _recognize_best
        r = sr.Recognizer()
        r.pause_threshold  = 0.8
        r.energy_threshold = 300

        while self._running:
            try:
                with sr.Microphone() as src:
                    r.adjust_for_ambient_noise(src, duration=0.3)
                    audio = r.listen(src, timeout=4, phrase_time_limit=8)
                text = _recognize_best(audio)
                if not text:
                    continue

                if "jarvis" in text:
                    self.hotword_detected.emit()
                    cmd = (text.replace("hey jarvis", "")
                               .replace("jarvis", "")
                               .strip())
                    if cmd:
                        self.command_received.emit(cmd)
                    else:
                        # Listen for follow-up command
                        try:
                            with sr.Microphone() as src:
                                r.adjust_for_ambient_noise(src, duration=0.2)
                                audio2 = r.listen(src, timeout=5, phrase_time_limit=10)
                            cmd2 = _recognize_best(audio2)
                            if cmd2:
                                self.command_received.emit(cmd2)
                            else:
                                self.listen_timeout.emit()
                        except Exception:
                            self.listen_timeout.emit()
            except Exception:
                continue

    def stop(self):
        self._running = False


# ═══════════════════════════════════════════════════════════════════════════════
#  INFO CARD DATA FETCHER
# ═══════════════════════════════════════════════════════════════════════════════
class InfoCardFetcher(QThread):
    data_ready = pyqtSignal(dict)

    def run(self):
        info = {}
        # Time
        now = datetime.datetime.now()
        info["time"] = now.strftime("%I:%M %p")
        info["date"] = now.strftime("%a, %d %b")

        # Battery
        try:
            import psutil
            b = psutil.sensors_battery()
            if b:
                info["battery"] = f"{b.percent:.0f}%"
                info["charging"] = b.power_plugged
            else:
                info["battery"] = "Desktop"
                info["charging"] = False
        except Exception:
            info["battery"] = "N/A"
            info["charging"] = False

        # Bitcoin price
        try:
            import requests
            r = requests.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": "bitcoin", "vs_currencies": "usd", "include_24hr_change": "true"},
                timeout=5
            )
            d = r.json().get("bitcoin", {})
            price  = d.get("usd", 0)
            change = d.get("usd_24h_change", 0)
            sign   = "+" if change >= 0 else ""
            info["btc"]        = f"${price:,.0f}"
            info["btc_change"] = f"{sign}{change:.1f}%"
            info["btc_up"]     = change >= 0
        except Exception:
            info["btc"]        = "N/A"
            info["btc_change"] = ""
            info["btc_up"]     = True

        # Weather (via wttr.in — no API key needed)
        try:
            from config import DEFAULT_CITY
            import requests as rq
            r = rq.get(f"https://wttr.in/{DEFAULT_CITY}", params={"format": "j1"}, timeout=5)
            d = r.json()
            cc = d["current_condition"][0]
            info["weather"]      = f"{cc['temp_C']}°C"
            info["weather_desc"] = cc["weatherDesc"][0]["value"].title()
            info["weather_city"] = DEFAULT_CITY
        except Exception:
            info["weather"]      = "--°C"
            info["weather_desc"] = ""
            info["weather_city"] = ""

        self.data_ready.emit(info)


# ═══════════════════════════════════════════════════════════════════════════════
#  UI SIGNALS BRIDGE (for executor to control window)
# ═══════════════════════════════════════════════════════════════════════════════
class UISignalsBridge:
    def __init__(self, window):
        self._win = window

    def minimize(self):
        self._win.hide_to_tray()

    def show(self):
        self._win.show_window()


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN JARVIS WINDOW
# ═══════════════════════════════════════════════════════════════════════════════
class JarvisWindow(QMainWindow):
    # Signals for thread-safe UI updates
    _chat_sig   = pyqtSignal(str, str)   # (sender, message)
    _status_sig = pyqtSignal(str)        # status text
    _viz_sig    = pyqtSignal(str)        # visualizer state

    def __init__(self):
        super().__init__()
        self._workers = []   # keep refs to threads
        self._ui_bridge = UISignalsBridge(self)

        self._setup_window()
        self._build_ui()
        self._setup_tray()
        self._connect_signals()
        self._start_hotword()
        self._refresh_cards()

        # Auto-refresh cards every 60 s
        self._card_timer = QTimer(self)
        self._card_timer.timeout.connect(self._refresh_cards)
        self._card_timer.start(60_000)

        # Startup greeting
        QTimer.singleShot(600, self._greet)

        # Register startup
        QTimer.singleShot(2000, startup_mod.add_to_startup)

    # ── window geometry ──────────────────────────────────────────────────────
    def _setup_window(self):
        self.setWindowTitle("JARVIS")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(420, 700)
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - 440, screen.height() - 730)

    # ── build all widgets ────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        # ── header ───────────────────────────────────────────────────────
        header = QWidget()
        header.setObjectName("header")
        hlay = QHBoxLayout(header)
        hlay.setContentsMargins(10, 8, 10, 8)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        lbl_title = QLabel("J.A.R.V.I.S.")
        lbl_title.setObjectName("title")
        lbl_sub   = QLabel("Just A Rather Very Intelligent System")
        lbl_sub.setObjectName("subtitle")
        title_col.addWidget(lbl_title)
        title_col.addWidget(lbl_sub)

        hlay.addLayout(title_col)
        hlay.addStretch()

        btn_min = QPushButton("−")
        btn_min.setObjectName("btn_ctrl")
        btn_min.setFixedSize(28, 28)
        btn_min.setToolTip("Minimize to tray")
        btn_min.clicked.connect(self.hide_to_tray)

        btn_close = QPushButton("×")
        btn_close.setObjectName("btn_ctrl_close")
        btn_close.setFixedSize(28, 28)
        btn_close.setToolTip("Exit JARVIS")
        btn_close.clicked.connect(self._quit_app)

        hlay.addWidget(btn_min)
        hlay.addWidget(btn_close)
        root.addWidget(header)

        # ── status bar ───────────────────────────────────────────────────
        self._lbl_status = QLabel("● STANDBY — Say 'Hey JARVIS' anytime")
        self._lbl_status.setObjectName("status")
        self._lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._lbl_status)

        # ── visualizer ───────────────────────────────────────────────────
        viz_row = QHBoxLayout()
        viz_row.addStretch()
        self._visualizer = VoiceVisualizer()
        viz_row.addWidget(self._visualizer)
        viz_row.addStretch()
        root.addLayout(viz_row)

        # ── info cards ───────────────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(6)
        self._card_time    = self._make_card("TIME",    "--:--",   "-- ---")
        self._card_weather = self._make_card("WEATHER", "--°C",    "Lahore")
        self._card_battery = self._make_card("BATTERY", "--%",     "...")
        self._card_btc     = self._make_card("BITCOIN", "$--",     "")
        for c in [self._card_time, self._card_weather,
                  self._card_battery, self._card_btc]:
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        # ── divider ──────────────────────────────────────────────────────
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setObjectName("divider")
        root.addWidget(line)

        # ── chat area ────────────────────────────────────────────────────
        self._scroll = QScrollArea()
        self._scroll.setObjectName("chat_scroll")
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._chat_widget = QWidget()
        self._chat_layout = QVBoxLayout(self._chat_widget)
        self._chat_layout.setContentsMargins(4, 4, 4, 4)
        self._chat_layout.setSpacing(8)
        self._chat_layout.addStretch()
        self._scroll.setWidget(self._chat_widget)
        root.addWidget(self._scroll, stretch=1)

        # ── input area ───────────────────────────────────────────────────
        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self._input = QLineEdit()
        self._input.setObjectName("command_input")
        self._input.setPlaceholderText("Type a command or say 'Hey JARVIS'...")
        self._input.returnPressed.connect(self._on_send)
        input_row.addWidget(self._input)

        btn_mic = QPushButton("🎤")
        btn_mic.setObjectName("btn_action")
        btn_mic.setFixedSize(42, 42)
        btn_mic.setToolTip("Listen now")
        btn_mic.clicked.connect(self._on_mic)

        btn_send = QPushButton("➤")
        btn_send.setObjectName("btn_action")
        btn_send.setFixedSize(42, 42)
        btn_send.clicked.connect(self._on_send)

        input_row.addWidget(btn_mic)
        input_row.addWidget(btn_send)
        root.addLayout(input_row)

        self._apply_styles()

    # ── info card helper ─────────────────────────────────────────────────────
    def _make_card(self, label: str, value: str, sub: str) -> QFrame:
        card = QFrame()
        card.setObjectName("info_card")
        lay  = QVBoxLayout(card)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(2)

        lbl_l = QLabel(label)
        lbl_l.setObjectName("card_label")
        lbl_l.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_v = QLabel(value)
        lbl_v.setObjectName("card_value")
        lbl_v.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_s = QLabel(sub)
        lbl_s.setObjectName("card_sub")
        lbl_s.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(lbl_l)
        lay.addWidget(lbl_v)
        lay.addWidget(lbl_s)

        # store refs
        card._val = lbl_v
        card._sub = lbl_s
        return card

    def _update_card(self, card: QFrame, value: str, sub: str = ""):
        card._val.setText(value)
        card._sub.setText(sub)

    # ── stylesheet ───────────────────────────────────────────────────────────
    def _apply_styles(self):
        self.setStyleSheet(f"""
        QMainWindow, QWidget#central {{
            background: rgba(10, 14, 26, 0.97);
            border: 1px solid {C_BORDER};
            border-radius: 18px;
        }}
        QWidget#header {{
            background: rgba(13, 21, 38, 0.8);
            border-bottom: 1px solid {C_BORDER};
            border-radius: 14px 14px 0 0;
        }}
        QLabel#title {{
            color: {C_CYAN};
            font-size: 20px;
            font-weight: 700;
            font-family: 'Courier New', monospace;
            letter-spacing: 5px;
        }}
        QLabel#subtitle {{
            color: {C_MUTED};
            font-size: 9px;
            letter-spacing: 1.5px;
            font-family: 'Courier New', monospace;
        }}
        QLabel#status {{
            color: {C_CYAN};
            font-size: 10px;
            letter-spacing: 2px;
            font-family: monospace;
            padding: 3px 0;
        }}
        QScrollArea#chat_scroll {{
            background: transparent;
            border: none;
        }}
        QWidget {{
            background: transparent;
        }}
        QFrame#info_card {{
            background: rgba(13, 21, 38, 0.85);
            border: 1px solid {C_BORDER};
            border-radius: 10px;
            min-width: 80px;
        }}
        QLabel#card_label {{
            color: {C_MUTED};
            font-size: 8px;
            letter-spacing: 1.5px;
            font-family: monospace;
        }}
        QLabel#card_value {{
            color: {C_CYAN};
            font-size: 13px;
            font-weight: 700;
            font-family: monospace;
        }}
        QLabel#card_sub {{
            color: {C_MUTED};
            font-size: 8px;
        }}
        QFrame#divider {{
            border: none;
            border-top: 1px solid {C_BORDER};
            margin: 0 4px;
        }}
        QLineEdit#command_input {{
            background: rgba(13, 21, 38, 0.95);
            border: 1px solid {C_BORDER};
            border-radius: 22px;
            color: {C_TEXT};
            font-size: 13px;
            padding: 10px 18px;
            font-family: 'Segoe UI', sans-serif;
        }}
        QLineEdit#command_input:focus {{
            border: 1px solid {C_CYAN};
        }}
        QPushButton#btn_action {{
            background: rgba(0, 212, 255, 0.1);
            border: 1px solid {C_CYAN};
            border-radius: 21px;
            color: {C_CYAN};
            font-size: 16px;
        }}
        QPushButton#btn_action:hover {{
            background: rgba(0, 212, 255, 0.25);
        }}
        QPushButton#btn_action:pressed {{
            background: rgba(0, 212, 255, 0.45);
        }}
        QPushButton#btn_ctrl {{
            background: rgba(0, 212, 255, 0.08);
            border: 1px solid {C_BORDER};
            border-radius: 14px;
            color: {C_MUTED};
            font-size: 18px;
            font-weight: bold;
        }}
        QPushButton#btn_ctrl:hover {{
            background: rgba(0, 212, 255, 0.2);
            color: {C_CYAN};
        }}
        QPushButton#btn_ctrl_close {{
            background: rgba(255, 51, 85, 0.08);
            border: 1px solid rgba(255, 51, 85, 0.3);
            border-radius: 14px;
            color: rgba(255, 51, 85, 0.7);
            font-size: 18px;
            font-weight: bold;
        }}
        QPushButton#btn_ctrl_close:hover {{
            background: rgba(255, 51, 85, 0.25);
            color: {C_RED};
        }}
        QScrollBar:vertical {{
            background: transparent;
            width: 4px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background: {C_BORDER};
            border-radius: 2px;
            min-height: 20px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        """)

    # ── system tray ──────────────────────────────────────────────────────────
    def _setup_tray(self):
        # Create a simple cyan circle icon programmatically
        pix = QPixmap(32, 32)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QBrush(QColor(C_CYAN)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(2, 2, 28, 28)
        # Draw "J" letter
        p.setPen(QPen(QColor(C_BG)))
        font = QFont("Arial", 14, QFont.Weight.Bold)
        p.setFont(font)
        p.drawText(QRect(0, 0, 32, 32), Qt.AlignmentFlag.AlignCenter, "J")
        p.end()

        self._tray = QSystemTrayIcon(QIcon(pix), self)
        self._tray.setToolTip("JARVIS — Active and Listening")

        menu = QMenu()
        act_show = menu.addAction("🤖  Open JARVIS")
        act_show.triggered.connect(self.show_window)
        menu.addSeparator()
        act_info = menu.addAction("● Listening for 'Hey JARVIS'")
        act_info.setEnabled(False)
        menu.addSeparator()
        act_quit = menu.addAction("✕  Exit JARVIS")
        act_quit.triggered.connect(self._quit_app)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._tray_activated)
        self._tray.show()

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window()

    def hide_to_tray(self):
        self.hide()
        self._tray.showMessage(
            "JARVIS", "Running in background. Say 'Hey JARVIS' anytime.",
            QSystemTrayIcon.MessageIcon.Information, 2000
        )

    def show_window(self):
        self.show()
        self.raise_()
        self.activateWindow()

    # ── signals + connections ─────────────────────────────────────────────────
    def _connect_signals(self):
        self._chat_sig.connect(self._add_bubble)
        self._status_sig.connect(self._set_status)
        self._viz_sig.connect(self._visualizer.set_state)

    # ── hotword thread ────────────────────────────────────────────────────────
    def _start_hotword(self):
        self._hotword = HotwordListener()
        self._hotword.hotword_detected.connect(self._on_hotword)
        self._hotword.command_received.connect(self._process_command)
        self._hotword.listen_timeout.connect(self._on_hotword_timeout)
        self._hotword.start()

    def _on_hotword(self):
        self.show_window()
        self._status_sig.emit("● LISTENING...")
        self._viz_sig.emit("listening")
        # Play a subtle chime to confirm listening
        try:
            import winsound
            winsound.Beep(1200, 100)
            winsound.Beep(1500, 100)
        except Exception:
            pass

    def _on_hotword_timeout(self):
        """Called when hotword follow-up listen times out."""
        self._status_sig.emit("● STANDBY — Say 'Hey JARVIS' anytime")
        self._viz_sig.emit("standby")

    # ── info card refresh ─────────────────────────────────────────────────────
    def _refresh_cards(self):
        fetcher = InfoCardFetcher()
        fetcher.data_ready.connect(self._apply_card_data)
        fetcher.start()
        self._workers.append(fetcher)

    def _apply_card_data(self, info: dict):
        self._update_card(self._card_time,    info.get("time", "--"),    info.get("date", ""))
        self._update_card(self._card_weather, info.get("weather", "--"), info.get("weather_desc", ""))
        batt    = info.get("battery", "--")
        charging = "⚡ Charging" if info.get("charging") else "🔋"
        self._update_card(self._card_battery, batt, charging)
        chg_color = C_GREEN if info.get("btc_up", True) else C_RED
        self._card_btc._val.setStyleSheet(f"color: {chg_color}; font-size: 13px; font-weight: 700; font-family: monospace;")
        self._update_card(self._card_btc, info.get("btc", "--"), info.get("btc_change", ""))

    # ── greeting ──────────────────────────────────────────────────────────────
    def _greet(self):
        hour = datetime.datetime.now().hour
        if hour < 12:
            period = "morning"
        elif hour < 17:
            period = "afternoon"
        else:
            period = "evening"
        msg = f"Good {period}, {USER_NAME}. J.A.R.V.I.S. is online and all systems are operational."
        self._add_bubble("JARVIS", msg)
        self._set_status("● STANDBY — Say 'Hey JARVIS' anytime")
        from voice import speak
        speak(msg)

    # ── chat bubble ───────────────────────────────────────────────────────────
    def _add_bubble(self, sender: str, text: str):
        is_user  = (sender == "You")
        wrapper  = QHBoxLayout()
        wrapper.setContentsMargins(0, 0, 0, 0)

        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setMaximumWidth(300)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        ts = datetime.datetime.now().strftime("%I:%M %p")
        if is_user:
            bubble.setStyleSheet(f"""
                background: rgba(0, 100, 200, 0.25);
                border: 1px solid {C_BLUE};
                border-radius: 14px 4px 14px 14px;
                color: {C_TEXT};
                padding: 9px 13px;
                font-size: 13px;
                font-family: 'Segoe UI', sans-serif;
            """)
            wrapper.addStretch()
            col = QVBoxLayout()
            col.setSpacing(2)
            col.addWidget(bubble)
            ts_lbl = QLabel(f"You  {ts}")
            ts_lbl.setStyleSheet(f"color: {C_MUTED}; font-size: 9px;")
            ts_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
            col.addWidget(ts_lbl)
            wrapper.addLayout(col)
        else:
            bubble.setStyleSheet(f"""
                background: rgba(0, 212, 255, 0.07);
                border: 1px solid {C_DARK_CYAN};
                border-radius: 4px 14px 14px 14px;
                color: {C_TEXT};
                padding: 9px 13px;
                font-size: 13px;
                font-family: 'Segoe UI', sans-serif;
            """)
            col = QVBoxLayout()
            col.setSpacing(2)
            col.addWidget(bubble)
            ts_lbl = QLabel(f"JARVIS  {ts}")
            ts_lbl.setStyleSheet(f"color: {C_MUTED}; font-size: 9px;")
            col.addWidget(ts_lbl)
            wrapper.addLayout(col)
            wrapper.addStretch()

        container = QWidget()
        container.setLayout(wrapper)
        # Insert before the stretch at end
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, container)

        # Auto-scroll
        QTimer.singleShot(50, lambda: self._scroll.verticalScrollBar().setValue(
            self._scroll.verticalScrollBar().maximum()
        ))

    # ── status bar ────────────────────────────────────────────────────────────
    def _set_status(self, text: str):
        self._lbl_status.setText(text)
        if "LISTEN" in text:
            self._lbl_status.setStyleSheet(f"color: {C_CYAN}; font-size: 10px; letter-spacing: 2px; font-family: monospace;")
        elif "PROCESS" in text:
            self._lbl_status.setStyleSheet(f"color: {C_ORANGE}; font-size: 10px; letter-spacing: 2px; font-family: monospace;")
        elif "SPEAK" in text:
            self._lbl_status.setStyleSheet(f"color: {C_GREEN}; font-size: 10px; letter-spacing: 2px; font-family: monospace;")
        else:
            self._lbl_status.setStyleSheet(f"color: {C_MUTED}; font-size: 10px; letter-spacing: 2px; font-family: monospace;")

    # ── input handlers ────────────────────────────────────────────────────────
    def _on_send(self):
        cmd = self._input.text().strip()
        if not cmd:
            return
        self._input.clear()
        self._process_command(cmd)

    def _on_mic(self):
        self._set_status("● LISTENING...")
        self._viz_sig.emit("listening")
        try:
            import winsound
            winsound.Beep(1200, 100)
            winsound.Beep(1500, 100)
        except Exception:
            pass

        def _listen():
            from voice import listen
            result = listen()
            if result:
                self._chat_sig.emit("You", result)
                self._run_command(result)
            else:
                self._status_sig.emit("● STANDBY — Say 'Hey JARVIS' anytime")
                self._viz_sig.emit("standby")
        threading.Thread(target=_listen, daemon=True).start()

    def _process_command(self, cmd: str):
        self._chat_sig.emit("You", cmd)
        self._run_command(cmd)

    def _run_command(self, cmd: str):
        self._status_sig.emit("● PROCESSING...")
        self._viz_sig.emit("processing")

        worker = CommandWorker(cmd, self._ui_bridge)
        worker.result_ready.connect(self._on_result)
        worker.start()
        self._workers.append(worker)

    def _on_result(self, result: str):
        self._chat_sig.emit("JARVIS", result)
        self._status_sig.emit("● SPEAKING...")
        self._viz_sig.emit("speaking")

        def _done():
            self._status_sig.emit("● STANDBY — Say 'Hey JARVIS' anytime")
            self._viz_sig.emit("standby")

        from voice import speak
        speak(result, on_done=_done)

    # ── drag to move window ───────────────────────────────────────────────────
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, "_drag_pos"):
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    # ── quit ─────────────────────────────────────────────────────────────────
    def _quit_app(self):
        self._hotword.stop()
        self._tray.hide()
        QApplication.quit()

    def closeEvent(self, event):
        event.ignore()
        self.hide_to_tray()
