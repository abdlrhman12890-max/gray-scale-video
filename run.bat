@echo off
setlocal
cd /d "%~dp0"
title Gray Scale Video

set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=py -3"
%PY% --version >nul 2>nul
if errorlevel 1 goto nopython

if not exist "venv\Scripts\python.exe" (
    echo First run: creating a private Python environment in this folder...
    %PY% -m venv venv
    if errorlevel 1 goto venvfail
)

set "VPY=venv\Scripts\python.exe"
"%VPY%" -c "import django, cv2, imageio, cloudinary" >nul 2>nul
if errorlevel 1 (
    echo Installing the requirements. This is about 100 MB and needs internet...
    "%VPY%" -m pip install --disable-pip-version-check --quiet -r requirements.txt
    if errorlevel 1 goto pipfail
)

if "%DJANGO_SECRET_KEY%"=="" (
    pushd "venv\Scripts"
    for /f "delims=" %%K in ('python.exe -c "import secrets;print(secrets.token_urlsafe(50))"') do set "DJANGO_SECRET_KEY=%%K"
    popd
    echo No DJANGO_SECRET_KEY set: generated one for this run only.
)
if "%DJANGO_SECRET_KEY%"=="" (
    echo Could not generate DJANGO_SECRET_KEY. Set it yourself and run this file again.
    pause
    exit /b 1
)

echo Preparing the database...
"%VPY%" manage.py migrate --noinput

echo Starting the server on http://127.0.0.1:8000/
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:8000/"
echo Keep this window open while you use the app. Closing it stops it.
"%VPY%" manage.py runserver 127.0.0.1:8000 --insecure
goto end

:nopython
echo.
echo Python is not installed, or it is not on PATH.
echo Install Python 3.10 or newer from https://www.python.org/downloads/
echo and tick "Add python.exe to PATH" during setup, then run this file again.
echo.
pause
exit /b 1

:venvfail
echo.
echo Could not create the virtual environment (venv) in this folder.
echo.
pause
exit /b 1

:pipfail
echo.
echo Could not install the requirements. Check the internet connection and run this file again.
echo.
pause
exit /b 1

:end
echo.
echo Server stopped.
pause
