@echo off
setlocal
pushd "%~dp0" || exit /b 1
call system\run.cmd external %*
set "result=%errorlevel%"
popd
exit /b %result%
