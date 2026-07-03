"""
main.py — JARVIS Entry Point
Run this file to launch the always-on desktop assistant.
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from app import JarvisWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    app.setQuitOnLastWindowClosed(False)   # keep alive when window is hidden

    # High-DPI support (Qt 6.7+ removed this attribute; no longer needed)

    window = JarvisWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
