@echo off
REM ========================================
REM Run Enhanced Detection API Server
REM ========================================

echo.
echo ========================================
echo Starting Detection API Server
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if enhanced_api.py exists
if not exist "enhanced_api.py" (
    echo [ERROR] enhanced_api.py not found
    echo Please ensure all files are in the correct directory
    pause
    exit /b 1
)

echo [INFO] Starting server...
echo.
echo Server will be available at:
echo   - UI:       http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the API server
python enhanced_api.py

pause
