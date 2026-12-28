@echo off
setlocal
pushd "%~dp0" || exit /b 1
call runtime\run.cmd external %*
set "result=%errorlevel%"
popd
exit /b %result%
