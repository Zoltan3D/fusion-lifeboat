@echo off
rem Fusion Lifeboat - live monitor (read only). Double-click to start.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0FusionLifeboat-Monitor.ps1" %*
if errorlevel 1 pause
