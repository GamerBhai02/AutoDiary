@echo off
cd /d "%~dp0"
py -3 diary.py
if errorlevel 1 pause
