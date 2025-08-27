@echo off
color 0A
title AI Sock Design Converter - Smart Detection Edition

echo ========================================================
echo.
echo    AI Sock Design Converter - Smart Detection Edition
echo.
echo ========================================================
echo.
echo New Features:
echo  * Smart sock shape detection
echo  * Automatic pattern extraction from socks
echo  * Full image processing for non-sock images
echo  * High-quality hand-style dot matrix generation
echo.
echo --------------------------------------------------------

echo Checking Python environment...
python --version
if %errorlevel% neq 0 (
    color 0C
    echo ERROR: Python not found, please install Python 3.8+
    echo.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python environment OK
echo.
echo Checking virtual environment...
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        color 0C
        echo Failed to create virtual environment
        pause
        exit /b 1
    )
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing/updating dependencies...
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    color 0E
    echo Warning: Some dependencies may have issues, but continuing...
)

echo.
echo Creating required directories...
if not exist "uploads" mkdir uploads
if not exist "outputs" mkdir outputs
if not exist "static" mkdir static
if not exist "templates" mkdir templates

echo Environment setup complete
echo.
echo --------------------------------------------------------
echo Starting Web Application...
echo.
echo Application URL: http://localhost:5000
echo Local Network:  http://127.0.0.1:5000
echo.
echo Instructions:
echo   1. Open the above URL in your browser
echo   2. Upload sock design or any image
echo   3. System will auto-detect if it's a sock
echo   4. Sock images: Auto-extract pattern area
echo   5. Other images: Process full image content
echo.
echo Press Ctrl+C to stop server
echo --------------------------------------------------------
echo.

python app.py

echo.
echo --------------------------------------------------------
if %errorlevel% equ 0 (
    color 0A
    echo Application closed normally
) else (
    color 0C
    echo Application exited with error (code: %errorlevel%)
    echo.
    echo Common solutions:
    echo   * Check if port 5000 is in use
    echo   * Ensure all dependencies are installed
    echo   * Check error messages above
)

echo.
echo Tips: 
echo   * To restart, double-click start.bat again
echo   * For help, check README.md documentation
echo.
pause
