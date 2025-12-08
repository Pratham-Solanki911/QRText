# Enhanced QR/DataMatrix & OCR Detection System

A production-ready FastAPI-based system for detecting QR codes, DataMatrix codes, and performing OCR with proper tilted bounding box detection.

## Features

✅ **Multi-Code Detection**
- QR Codes
- DataMatrix Codes
- Barcodes (EAN, UPC, etc.)

✅ **Advanced OCR**
- PaddleOCR integration
- GPU acceleration support
- Confidence filtering

✅ **Tilted Bounding Boxes**
- Automatic rotation detection
- Proper 4-point polygon boxes for rotated codes
- Visual indicators for tilted detections

✅ **Modern Web UI**
- Drag-and-drop image upload
- Real-time results display
- Annotated image visualization
- Mobile-responsive design

✅ **Image Enhancement**
- CLAHE enhancement
- Inverted processing for light-on-dark codes
- Multiple preprocessing variants

## System Requirements

- **Python**: 3.8 or higher
- **GPU** (optional but recommended): NVIDIA GPU with CUDA 12.6
- **RAM**: Minimum 8GB
- **Disk Space**: ~5GB for dependencies

## Quick Start

### 1. Setup (First Time)

Run the setup script to install all dependencies:

```batch
setup.bat
```

This will:
- Create a Python virtual environment
- Install FastAPI, OpenCV, and NumPy
- Install pylibdmtx and pyzbar for code detection
- Install PaddlePaddle GPU and PaddleOCR
- Verify all installations

**Note**: Initial setup takes 10-15 minutes due to PaddlePaddle download.

### 2. Run the Server

```batch
run_server.bat
```

Or manually:

```batch
venv\Scripts\activate
python enhanced_api.py
```

### 3. Access the Application

- **Web UI**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Usage

### Web Interface

1. Open http://localhost:8000 in your browser
2. Drag and drop an image or click to browse
3. Configure options:
   - **Image Enhancement**: Enable for difficult-to-read codes
   - **Annotated Image**: Show bounding boxes on output
   - **OCR Confidence**: Adjust minimum confidence threshold
4. Click "Detect All"
5. View results with codes, text, and annotated image

### API Endpoints

#### 1. Detect All (Recommended)

```bash
POST /api/detect-all/
```

Detects QR codes, DataMatrix codes, and performs OCR in one request.

**Parameters**:
- `file`: Image file (multipart/form-data)
- `try_enhancements`: Boolean (default: true)
- `min_ocr_confidence`: Float 0.0-1.0 (default: 0.5)
- `return_image`: Boolean (default: true)

**Example Response**:
```json
{
  "filename": "test.jpg",
  "total_detections": 5,
  "codes_found": 2,
  "text_blocks_found": 3,
  "detections": [
    {
      "type": "DataMatrix",
      "content": "ABC123456",
      "confidence": 1.0,
      "bbox": [[100, 50], [200, 55], [195, 150], [95, 145]],
      "is_tilted": true
    },
    {
      "type": "OCR",
      "content": "Serial Number",
      "confidence": 0.95,
      "bbox": [[50, 200], [250, 200], [250, 230], [50, 230]],
      "is_tilted": false
    }
  ],
  "annotated_image": "data:image/png;base64,..."
}
```

#### 2. Detect Codes Only

```bash
POST /api/detect-codes/
```

Only detect QR/DataMatrix codes (faster).

#### 3. Detect Text Only

```bash
POST /api/detect-text/
```

Only perform OCR.

### Python Client Example

```python
import requests

# Detect all
with open("image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/detect-all/",
        files={"file": f},
        data={
            "try_enhancements": True,
            "min_ocr_confidence": 0.5,
            "return_image": True
        }
    )

result = response.json()
print(f"Found {result['total_detections']} detections")

for detection in result['detections']:
    print(f"{detection['type']}: {detection['content']}")
    print(f"  Tilted: {detection['is_tilted']}")
    print(f"  BBox: {detection['bbox']}")
```

### Command Line Testing

```bash
# Activate virtual environment
venv\Scripts\activate

# Test with cURL
curl -X POST "http://localhost:8000/api/detect-all/" \
  -F "file=@image.jpg" \
  -F "try_enhancements=true" \
  -F "min_ocr_confidence=0.5"
```

## Project Structure

```
project/
├── enhanced_api.py          # Main FastAPI application
├── enhanced_code_reader.py  # Code detection with tilted bboxes
├── paddle_ocr.py           # OCR wrapper
├── ui.html                 # Modern web interface
├── setup.bat              # Installation script
├── run_server.bat         # Server launcher
├── test_installation.bat  # Verify setup
├── diagnose_libs.py       # Library diagnostics
└── requirements.txt       # Dependencies
```

## Configuration

### GPU Memory Optimization

For systems with limited VRAM (e.g., GTX 1650 4GB):

```python
# In paddle_ocr.py
ocr = PaddleOCR(
    use_gpu=True,
    use_angle_cls=True,  # Can disable if not needed
    det_db_box_thresh=0.5,  # Adjust detection threshold
    rec_batch_num=6  # Reduce batch size
)
```

### Detection Sensitivity

```python
# In enhanced_code_reader.py
# Adjust tilt detection threshold
is_tilted = not (abs(angle) < 8 or abs(angle - 90) < 8)
# Change 8 to higher value for less sensitivity
```

## Troubleshooting

### Issue: "pylibdmtx DLL not found"

**Solution**: Install Microsoft Visual C++ Redistributable
- Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe

### Issue: "CUDA not available"

**Solution 1**: CPU Mode
```python
ocr = ProductionOCR(use_gpu=False)
```

**Solution 2**: Install CUDA 12.6
- Download from: https://developer.nvidia.com/cuda-downloads

### Issue: "No codes detected"

**Solutions**:
- Enable "Image Enhancement" option
- Ensure image is clear and well-lit
- Try increasing image resolution
- Check if code is damaged or obscured

### Issue: "Out of memory error"

**Solution**: Reduce batch size in `paddle_ocr.py`:
```python
rec_batch_num=3  # Default is 6
```

## Performance Tips

1. **Batch Processing**: Process multiple images by calling API in parallel
2. **GPU Acceleration**: Use NVIDIA GPU for 3-5x faster OCR
3. **Image Size**: Resize very large images (>4000px) before processing
4. **Enhancement**: Disable if processing clean, high-quality images

## Development

### Run Tests

```batch
test_installation.bat
```

### API Development

```bash
# Install dev dependencies
pip install pytest httpx

# Run with auto-reload
uvicorn enhanced_api:app --reload
```

### Add Custom Enhancement

Edit `enhanced_api.py`:

```python
def enhance_image_variants(image):
    variants = [image]
    
    # Add custom enhancement
    custom = your_enhancement_function(image)
    variants.append(custom)
    
    return variants
```

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Check troubleshooting section
- Review API documentation at `/docs`
- Test with `test_installation.bat`

## Acknowledgments

- **FastAPI**: Modern web framework
- **PaddleOCR**: OCR engine
- **pylibdmtx**: DataMatrix decoder
- **pyzbar**: QR code decoder
- **OpenCV**: Image processing
