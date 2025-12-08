@echo off
REM ========================================
REM Enhanced QR/DataMatrix & OCR API Setup
REM ========================================

echo.
echo ========================================
echo Enhanced Detection System Setup
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python detected
python --version

REM Check if virtual environment exists
if exist "venv\" (
    echo.
    echo [INFO] Virtual environment already exists
    choice /C YN /M "Do you want to recreate it"
    if errorlevel 2 goto :activate_venv
    if errorlevel 1 (
        echo [INFO] Removing old virtual environment...
        rmdir /s /q venv
    )
)

REM Create virtual environment
echo.
echo [STEP 1/5] Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment created

:activate_venv
REM Activate virtual environment
echo.
echo [STEP 2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

REM Upgrade pip
echo.
echo [STEP 3/5] Upgrading pip...
python -m pip install --upgrade pip
echo [OK] pip upgraded

REM Install dependencies
echo.
echo [STEP 4/5] Installing dependencies...
echo This may take several minutes...
echo.

REM Install basic dependencies
echo Installing FastAPI and web components...
pip install fastapi uvicorn python-multipart

REM Install code reading libraries
echo.
echo Installing code reading libraries...
pip install pylibdmtx pyzbar

REM Install OpenCV and NumPy
echo.
echo Installing image processing libraries...
pip install opencv-python numpy

REM Install PaddlePaddle GPU (CUDA 12.6)
echo.
echo Installing PaddlePaddle GPU...
echo This is the largest package and may take a while...
pip install paddlepaddle-gpu -i https://www.paddlepaddle.org.cn/packages/stable/cu126/

REM Install PaddleOCR 2.10.0 (proven working version)
echo.
echo ========================================
echo Installing PaddleOCR 2.10.0
echo (Proven working version with accurate bboxes)
echo ========================================
pip install paddleocr==2.10.0 Pillow

echo.
echo ========================================
echo [STEP 5/5] Verifying Installation
echo ========================================
echo.

REM Run version check
if exist "check_versions.py" (
    echo Running version checker...
    python check_versions.py
) else (
    echo Verifying basic imports...
    python -c "import paddle; import paddleocr; import cv2; import numpy; print('[OK] All libraries imported successfully')"
    python -c "import paddleocr; print(f'PaddleOCR version: {paddleocr.__version__}')"
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo IMPORTANT: Using PaddleOCR 2.10.0 (working version)
echo   - Uses .ocr() API method (not .predict())
echo   - Models in .paddleocr folder
echo   - Proven to work with accurate bounding boxes
echo.
echo Virtual Environment: venv\
echo Python: 
python --version
echo.
echo To start the API server:
echo   1. Run: run_server.bat
echo   2. Or manually:
echo      - Activate: venv\Scripts\activate
echo      - Run: python simple_api.py
echo.
echo To test OCR with your images:
echo   python paddle_ocr.py path\to\your\image.jpg
echo.
echo ========================================
echo.

pause