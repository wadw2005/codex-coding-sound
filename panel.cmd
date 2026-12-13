@echo off
py -3 -I -B "%~dp0plugins\coding-sound\sound.py" panel
if errorlevel 1 pause
