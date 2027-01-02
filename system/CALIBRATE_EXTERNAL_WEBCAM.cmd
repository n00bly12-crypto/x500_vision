@echo off
setlocal
pushd "%~dp0" || exit /b 1
call .\run.cmd external --calibrate
set "result=%errorlevel%"
popd
pause
exit /b %result%
