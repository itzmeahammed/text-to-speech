@echo off
echo Starting VoiceCast Backend Server...

:: Set Python path
set PYTHON_PATH=C:\Python312\python.exe

:: Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    %PYTHON_PATH% -m venv venv
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Install dependencies
echo Installing dependencies...
venv\Scripts\pip install -r requirements.txt

:: Start the server
echo Starting server...
venv\Scripts\python run.py

pause