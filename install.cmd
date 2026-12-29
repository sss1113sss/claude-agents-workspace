@echo off
rem Double-click to install the agents and skills for Claude Code.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\install.ps1"
pause
