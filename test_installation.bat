@echo off
REM ========================================
REM Quick Installation Test
REM ========================================

echo.
echo ========================================
echo Testing Installation
echo ========================================
echo.

REM Activate virtual environment
if exist "venv\" (
    call venv\Scripts\activate.bat
) else (
    echo [ERROR] Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

REM Test Python libraries
echo [TEST 1] Checking Python libraries...
python -c "import fastapi; print('[OK] FastAPI')"
python -c "import cv2; print('[OK] OpenCV')"
python -c "import numpy; print('[OK] NumPy')"

echo.
echo [TEST 2] Checking code reading libraries...
python diagnose_libs.py

echo.
echo [TEST 3] Checking PaddleOCR...
python -c "from paddle_ocr import check_installation; check_installation()"

echo.
echo ========================================
echo Test Complete
echo ========================================
echo.
echo If all tests passed, you can run the server with:
echo   run_server.bat
echo.

pause
