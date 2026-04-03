@echo off
echo ========================================
echo RAG Customer Support Bot - Frontend
echo ========================================
echo.

REM Activate virtual environment
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
    echo.
)

echo Starting Streamlit frontend...
echo Frontend will be available at: http://localhost:8501
echo.
echo Make sure the backend is running at: http://127.0.0.1:8000
echo.
echo Press Ctrl+C to stop the frontend
echo.

streamlit run frontend/app.py
