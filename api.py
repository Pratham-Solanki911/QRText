"""
Simple Working API - Based on Your Original Code
Uses the EXACT logic from run_user_code.py that works
"""

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import tempfile
import os
import base64
from pathlib import Path

# Use YOUR original modules
from enhanced_code_reader import decode_all_codes
from paddle_ocr import ProductionOCR


app = FastAPI(title="Simple Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OCR
ocr_engine = None

def get_ocr():
    global ocr_engine
    if ocr_engine is None:
        ocr_engine = ProductionOCR.get_instance()
    return ocr_engine


@app.post("/api/detect-all/")
async def detect_all(file: UploadFile = File(...)):
    """
    Detect codes and text - EXACT logic from your run_user_code.py
    """
    try:
        # Save uploaded file to temp
        contents = await file.read()
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
            tmp.write(contents)
            tmp_path = tmp.name
        
        try:
            print(f"\n[API] Processing: {file.filename}")
            print(f"[API] Temp file: {tmp_path}")
            
            # YOUR ORIGINAL CODE LOGIC:
            
            # 1. Detect codes
            img = cv2.imread(tmp_path)
            if img is None:
                return JSONResponse(
                    content={"error": "Could not read image file"},
                    status_code=400
                )
            
            print(f"[API] Image loaded: {img.shape}")
            
            codes = decode_all_codes(img, verbose=False)
            print(f"[API] Codes detected: {len(codes)}")
            
            # 2. Run OCR
            ocr = get_ocr()
            ocr_results, ms = ocr.read(tmp_path)
            print(f"[API] OCR detected: {len(ocr_results)} text blocks in {ms:.1f}ms")
            
            # 3. Draw on image (YOUR EXACT LOGIC)
            result_img = img.copy()
            
            if codes:
                print(f"[API] Drawing {len(codes)} code boxes...")
                for i, code in enumerate(codes):
                    # Draw box for Code (Green) - YOUR CODE
                    x1, y1, x2, y2 = code['bbox']
                    cv2.rectangle(result_img, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    label = f"{code['type']}: {code['data'][:30]}"
                    cv2.putText(result_img, label, (x1, y1 - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    print(f"[API]   Code {i+1}: {code['type']} = {code['data'][:50]}")
            
            # Draw OCR results (Blue) - YOUR EXACT CODE
            if ocr_results:
                print(f"[API] Drawing {len(ocr_results)} OCR boxes...")
                for i, r in enumerate(ocr_results):
                    # bbox is [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                    pts = np.array(r.bbox).astype(np.int32)
                    cv2.polylines(result_img, [pts], True, (255, 0, 0), 2)
                    
                    # Draw text for OCR
                    x1, y1 = int(r.bbox[0][0]), int(r.bbox[0][1])
                    cv2.putText(result_img, r.text[:30], (x1, y1 - 5), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
                    print(f"[API]   Text {i+1}: '{r.text}' ({r.confidence:.1%})")
            
            # Convert image to base64
            _, buffer = cv2.imencode('.png', result_img)
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            print(f"[API] Image encoded: {len(img_base64)} bytes")
            
            # Prepare response
            response = {
                "filename": file.filename,
                "codes": [
                    {
                        "type": code['type'],
                        "data": code['data'],
                        "bbox": code['bbox']
                    }
                    for code in codes
                ],
                "texts": [
                    {
                        "text": r.text,
                        "confidence": r.confidence,
                        "bbox": r.bbox
                    }
                    for r in ocr_results
                ],
                "annotated_image": f"data:image/png;base64,{img_base64}",
                "summary": {
                    "codes_found": len(codes),
                    "texts_found": len(ocr_results),
                    "total_detections": len(codes) + len(ocr_results)
                }
            }
            
            print(f"[API] ✅ Response ready: {len(codes)} codes, {len(ocr_results)} texts")
            return JSONResponse(content=response)
            
        finally:
            # Cleanup
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                
    except Exception as e:
        import traceback
        error_msg = str(e)
        trace = traceback.format_exc()
        print(f"[API] ❌ Error: {error_msg}")
        print(trace)
        return JSONResponse(
            content={"error": error_msg, "traceback": trace},
            status_code=500
        )


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve UI"""
    ui_path = Path(__file__).parent / "ui.html"
    if ui_path.exists():
        return HTMLResponse(content=ui_path.read_text(encoding='utf-8'))
    return {"message": "Simple Detection API", "endpoint": "/api/detect-all/"}


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("Simple Detection API - Using Your Working Code")
    print("=" * 60)
    print("Server: http://localhost:8000")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)