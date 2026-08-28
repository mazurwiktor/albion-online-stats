@echo off
if not "%1"=="am_admin" (powershell start -verb runas '%~f0' am_admin & exit /b)

net stop npcap
net start npcap
pause
