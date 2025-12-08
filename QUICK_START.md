# 🚀 QUICK START GUIDE

## Installation (One-time Setup)

### Step 1: Run Setup
Double-click: **`setup.bat`**

This will:
- Create virtual environment
- Install all dependencies (~10-15 minutes)
- Verify installation

### Step 2: Start Server
Double-click: **`run_server.bat`**

Server starts at: http://localhost:8000

## Using the Web UI

1. Open browser: http://localhost:8000
2. Drag & drop your image
3. Click "🔍 Detect All"
4. View results!

## What You Get

✅ **QR Code Content** - Decoded QR codes with data
✅ **DataMatrix Content** - Industrial codes decoded
✅ **OCR Text** - All readable text extracted
✅ **Tilted Bounding Boxes** - Proper boxes even for rotated codes
✅ **Annotated Image** - Visual results with colored boxes

## Color Coding

- 🟢 **Green boxes** = QR/DataMatrix codes
- 🔵 **Blue boxes** = OCR text
- 🟣 **Purple dot** = Rotation indicator (tilted code)

## Tips for Best Results

### For Difficult Codes:
✅ Enable "Image Enhancement"
✅ Use high-quality/high-resolution images
✅ Ensure good lighting

### For Speed:
❌ Disable "Image Enhancement" 
❌ Disable "Annotated Image"
✅ Lower OCR confidence threshold

## API Usage

### Python Example:
```python
import requests

with open("image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/detect-all/",
        files={"file": f}
    )

result = response.json()
print(f"Found: {result['total_detections']} items")
```

### cURL Example:
```bash
curl -X POST "http://localhost:8000/api/detect-all/" \
  -F "file=@image.jpg"
```

## Endpoints

- `/api/detect-all/` - Everything (codes + OCR)
- `/api/detect-codes/` - Only codes (faster)
- `/api/detect-text/` - Only OCR
- `/docs` - Interactive API docs

## Troubleshooting

### "Virtual environment not found"
→ Run `setup.bat` first

### "No codes detected"
→ Enable image enhancement
→ Check image quality
→ Ensure codes are visible and not damaged

### "Out of memory"
→ Close other programs
→ Use smaller images
→ Disable GPU in paddle_ocr.py (use_gpu=False)

## Files Overview

**Core Files:**
- `enhanced_api.py` - Main API server
- `enhanced_code_reader.py` - Code detection engine
- `paddle_ocr.py` - OCR engine
- `ui.html` - Web interface

**Scripts:**
- `setup.bat` - Install everything
- `run_server.bat` - Start server
- `test_installation.bat` - Verify setup

**Documentation:**
- `README.md` - Full documentation
- `QUICK_START.md` - This file

## Need Help?

1. Check README.md for detailed docs
2. Visit http://localhost:8000/docs for API reference
3. Run `test_installation.bat` to diagnose issues

---

**That's it! You're ready to detect codes and text!** 🎉
