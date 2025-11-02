@echo off
setlocal enabledelayedexpansion

echo Starting AI-Powered Chatbot...
echo =============================
echo.

echo Checking if virtual environment exists...
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found.
    echo Please run setup.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo.
echo Starting Flask application...
echo Access the chatbot at http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py
if %errorlevel% neq 0 (
    echo ERROR: Failed to start the application.
    pause
    exit /b 1
)