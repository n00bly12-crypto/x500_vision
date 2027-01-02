@echo off
setlocal
call "%~dp0..\LAPTOP_OBJECT_ARUCO.cmd" --check
set "result=%errorlevel%"
if /i not "%~1"=="--no-pause" pause
exit /b %result%
