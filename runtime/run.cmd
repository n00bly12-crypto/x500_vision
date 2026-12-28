@echo off
setlocal
title YOLO + ArUco camera - %1
pushd "%~dp0" || exit /b 1
set "PYTHONNOUSERSITE=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONPATH="
set "PYTHONHOME="
set "VENV=%LOCALAPPDATA%\Drone_Object_Aruco\venv"
set "PY=%VENV%\Scripts\python.exe"
if not exist "%PY%" goto setup
"%PY%" -B -c "import cv2,pygrabber,comtypes,onnxruntime; assert hasattr(cv2.aruco,'ArucoDetector')" >nul 2>&1
if not errorlevel 1 goto run
:setup
echo Preparing isolated ArUco environment. First launch requires internet.
if exist "%PY%" goto packages
set "BUNDLED=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
for %%V in (3.12 3.13 3.11 3.10) do (
    py -%%V -c "import sys;assert sys.maxsize > 2**32" >nul 2>&1
    if not errorlevel 1 (
        py -%%V -m venv "%VENV%"
        if errorlevel 1 goto failed
        goto packages
    )
)
if exist "%BUNDLED%" (
    "%BUNDLED%" -m venv "%VENV%"
    if errorlevel 1 goto failed
    goto packages
)
python -c "import sys; assert (3,10) <= sys.version_info[:2] <= (3,13) and sys.maxsize > 2**32" >nul 2>&1
if errorlevel 1 (
    echo Install Python 3.12 x64 from python.org with the py launcher, then retry.
    goto failed
)
python -m venv "%VENV%"
if errorlevel 1 goto failed
:packages
"%PY%" -m pip install --disable-pip-version-check --only-binary=:all: opencv-python==4.12.0.88 numpy==2.2.6 pygrabber==0.2 comtypes==1.5.1 onnxruntime==1.23.2
if errorlevel 1 goto failed
:run
"%PY%" -B -u object_aruco.py %*
if errorlevel 1 goto failed
popd
exit /b 0
:failed
popd
echo ArUco could not start. See the message above.
if "%~2"=="" pause
exit /b 1
