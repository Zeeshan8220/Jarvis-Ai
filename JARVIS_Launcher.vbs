' JARVIS Launcher - Run silently without any console window
' Double-click this file to start JARVIS

Set WshShell = CreateObject("WScript.Shell")
jarvisDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
pythonw = jarvisDir & "\venv\Scripts\pythonw.exe"
script  = jarvisDir & "\main.py"

' Run pythonw with hidden window (0 = hide)
WshShell.Run """" & pythonw & """ """ & script & """", 0, False
