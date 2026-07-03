@echo off
cd /d "%~dp0"
echo Starting JARVIS...
"%~dp0venv\Scripts\pythonw.exe" "%~dp0main.py"
exit
