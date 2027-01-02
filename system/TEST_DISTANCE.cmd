@echo off
setlocal
pushd "%~dp0" || exit /b 1
choice /c LE /m "L Laptop or E External webcam"
if errorlevel 3 exit /b 1
if errorlevel 2 (
  call .\run.cmd external --verify %*
) else (
  call .\run.cmd laptop --verify %*
)
set "result=%errorlevel%"
popd
pause
exit /b %result%
