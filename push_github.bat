@echo off
cd /d "%~dp0"
start powershell.exe -NoExit -ExecutionPolicy Bypass -File "force_push.ps1"
