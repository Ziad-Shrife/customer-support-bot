@echo off
echo ========================================
echo RAG Customer Support Bot - Startup
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo.

REM Check if requirements are installed
echo Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
)

REM Check for API key
if "%GROQ_API_KEY%"=="" (
    echo WARNING: GROQ_API_KEY environment variable not set!
    echo Please set it with: set GROQ_API_KEY=your_api_key_here
    echo Or in PowerShell: $env:GROQ_API_KEY="your_api_key_here"
    echo.
    echo Get your free API key from: https://console.groq.com/keys
    echo.
    pause
    exit /b 1
)

echo Starting backend server...
echo Backend will be available at: http://127.0.0.1:8000
echo API docs will be available at: http://127.0.0.1:8000/docs
echo.
echo To start the frontend, open a new terminal and run:
echo   streamlit run frontend/app.py
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn backend.main:app --reload --port 8000
