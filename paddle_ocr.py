r"""
PaddleOCR Module for Production Line OCR
Optimized for PaddleOCR 2.10.0 + GTX 1650 (4GB VRAM)

This version is proven to work with accurate bounding boxes.

Setup:
    pip install paddleocr==2.10.0
    pip install paddlepaddle-gpu -i https://www.paddlepaddle.org.cn/packages/stable/cu126/
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Tuple
import time


@dataclass
class OCRResult:
    """Single OCR detection result."""
    text: str
    confidence: float
    bbox: list  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]


class ProductionOCR:
    """
    PaddleOCR wrapper for production line tasks.
    Optimized for PaddleOCR 2.10.0 with accurate bounding boxes.
    """
    
    _instance: Optional['ProductionOCR'] = None
    
    def __init__(self, lang: str = "en", use_gpu: bool = True):
        from paddleocr import PaddleOCR
        
        # PaddleOCR 2.10.0 initialization
        self.ocr = PaddleOCR(
            use_angle_cls=True,  # Enable angle classification for rotated text
            lang=lang,
            use_gpu=use_gpu,
            show_log=False,
        )
        self.lang = lang
        self.use_gpu = use_gpu
    
    @classmethod
    def get_instance(cls, lang: str = "en", use_gpu: bool = True) -> 'ProductionOCR':
        """Get singleton instance (avoids reloading models)."""
        if cls._instance is None:
            cls._instance = cls(lang=lang, use_gpu=use_gpu)
        return cls._instance
    
    def read(self, image_path: str) -> Tuple[List[OCRResult], float]:
        """
        Read text from image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (results list, elapsed_ms)
        """
        start = time.perf_counter()
        
        # PaddleOCR 2.10.0 uses .ocr() method with cls parameter
        raw = self.ocr.ocr(str(image_path), cls=True)
        elapsed_ms = (time.perf_counter() - start) * 1000
        
        results = []
        if raw and raw[0]:
            for line in raw[0]:
                # Format: [bbox, (text, confidence)]
                results.append(OCRResult(
                    text=line[1][0],
                    confidence=line[1][1],
                    bbox=line[0]
                ))
        
        return results, elapsed_ms
    
    def get_texts(self, image_path: str, min_confidence: float = 0.0) -> List[str]:
        """Get text strings only."""
        results, _ = self.read(image_path)
        return [r.text for r in results if r.confidence >= min_confidence]
    
    def get_text_joined(self, image_path: str, separator: str = " ") -> str:
        """Get all text as single string."""
        return separator.join(self.get_texts(image_path))
    
    def extract_fields(self, image_path: str) -> dict[str, str]:
        """
        Extract KEY: VALUE pairs from image.
        
        Example:
            "SN: ABC123" -> {"SN": "ABC123"}
        """
        texts = self.get_texts(image_path)
        fields = {}
        
        for text in texts:
            if ":" in text:
                parts = text.split(":", 1)
                if len(parts) == 2:
                    key = parts[0].strip().upper()
                    value = parts[1].strip()
                    if key and value:
                        fields[key] = value
        
        return fields
    
    def find_by_prefix(self, image_path: str, prefix: str) -> Optional[str]:
        """Find value with specific prefix (e.g., 'SN:')."""
        fields = self.extract_fields(image_path)
        return fields.get(prefix.upper().rstrip(":"))
    
    def find_pattern(self, image_path: str, pattern: str) -> List[str]:
        """Find texts matching regex pattern."""
        import re
        texts = self.get_texts(image_path)
        regex = re.compile(pattern, re.IGNORECASE)
        return [t for t in texts if regex.search(t)]


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def check_installation() -> bool:
    """Verify PaddlePaddle and PaddleOCR installation."""
    print("=" * 70)
    print("INSTALLATION CHECK")
    print("=" * 70)
    
    # Check PaddlePaddle
    try:
        import paddle
        print(f"✓ PaddlePaddle: {paddle.__version__}")
        
        if paddle.device.is_compiled_with_cuda():
            gpu_count = paddle.device.cuda.device_count()
            print(f"✓ CUDA enabled: {gpu_count} GPU(s)")
            
            if gpu_count > 0:
                props = paddle.device.cuda.get_device_properties(0)
                vram = props.total_memory / (1024**3)
                print(f"✓ GPU 0: {props.name} ({vram:.1f} GB)")
        else:
            print("⚠ CUDA not available, using CPU")
    except ImportError:
        print("✗ PaddlePaddle not installed")
        return False
    
    # Check PaddleOCR
    try:
        import paddleocr
        from paddleocr import PaddleOCR
        print(f"✓ PaddleOCR: {paddleocr.__version__}")
        
        # Check version
        if paddleocr.__version__ != "2.10.0":
            print(f"⚠ WARNING: Using PaddleOCR {paddleocr.__version__}")
            print(f"  Recommended version: 2.10.0")
            print(f"  To install: pip install paddleocr==2.10.0")
    except ImportError:
        print("✗ PaddleOCR not installed")
        return False
    
    print("=" * 70)
    return True


def create_test_image(path: str = "test_label.png") -> str:
    """Create sample production label for testing."""
    from PIL import Image, ImageDraw
    
    img = Image.new('RGB', (350, 200), color='white')
    draw = ImageDraw.Draw(img)
    
    lines = [
        "SN: GTX1650-TEST-001",
        "BATCH: B2024120701",
        "QTY: 100 PCS",
        "STATUS: PASS"
    ]
    
    y = 20
    for line in lines:
        draw.text((25, y), line, fill='black')
        y += 40
    
    draw.rectangle([15, 10, 335, 190], outline='black', width=2)
    img.save(path)
    return path


# ============================================================================
# VISUAL TEST WITH IMSHOW
# ============================================================================

def test_with_imshow(image_path: str):
    """
    Test OCR with cv2.imshow - Visual debugging tool
    Shows original image vs detected text with bounding boxes
    """
    import cv2
    import numpy as np
    
    print("=" * 70)
    print("PADDLE OCR VISUAL TEST")
    print("=" * 70)
    
    if not Path(image_path).exists():
        print(f"❌ Error: Image not found: {image_path}")
        return
    
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"❌ Error: Could not read image: {image_path}")
        return
    
    print(f"📷 Image: {image_path}")
    print(f"   Size: {img.shape[1]}x{img.shape[0]}")
    
    # Run OCR
    print(f"\n🔍 Running OCR...")
    ocr = ProductionOCR.get_instance()
    ocr_results, ms = ocr.read(image_path)
    
    print(f"\n✅ Found {len(ocr_results)} text blocks in {ms:.1f}ms\n")
    
    if not ocr_results:
        print("⚠️  No text detected!")
        print("\nShowing original image...")
        cv2.imshow("Original (No Text Detected)", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        return
    
    # Print results
    print("📝 Detected Text:")
    print("-" * 70)
    for i, r in enumerate(ocr_results, 1):
        print(f"{i:2d}. '{r.text}'")
        print(f"    Confidence: {r.confidence:.1%}")
        print(f"    BBox: {r.bbox[0]} → {r.bbox[2]}")
    print("-" * 70)
    
    # Draw OCR results - YOUR EXACT WORKING CODE
    img_result = img.copy()
    for r in ocr_results:
        # bbox is [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        pts = np.array(r.bbox).astype(np.int32)
        cv2.polylines(img_result, [pts], True, (255, 0, 0), 2)
        
        # Draw text label
        x1, y1 = int(r.bbox[0][0]), int(r.bbox[0][1])
        cv2.putText(img_result, r.text[:30], (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
    
    # Show side by side
    h, w = img.shape[:2]
    combined = np.hstack([img, img_result])
    
    # Add labels
    cv2.putText(combined, "ORIGINAL", (20, 40), 
               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(combined, "WITH OCR BOXES", (w + 20, 40), 
               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    
    # Scale to 480px height for display
    target_height = 480
    combined_h, combined_w = combined.shape[:2]
    
    if combined_h > target_height:
        scale = target_height / combined_h
        new_w = int(combined_w * scale)
        combined_display = cv2.resize(combined, (new_w, target_height), 
                                     interpolation=cv2.INTER_AREA)
        print(f"\n📐 Scaled for display: {combined_w}x{combined_h} → {new_w}x{target_height}")
    else:
        combined_display = combined
        print(f"\n📐 Display size: {combined_w}x{combined_h}")
    
    # Display
    print(f"\n👁️  Displaying result...")
    print(f"   Press any key to close the window")
    
    cv2.imshow("OCR Test - Original vs Detected", combined_display)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    # Save result
    output_path = Path(image_path).stem + "_ocr_result.png"
    cv2.imwrite(output_path, img_result)
    print(f"\n💾 Saved result to: {output_path}")
    
    print("\n" + "=" * 70)
    print("✅ Test complete!")
    print("=" * 70)


# ============================================================================
# MAIN - Run standalone test
# ============================================================================

if __name__ == "__main__":
    import sys
    
    # if len(sys.argv) > 1:
    #     # Visual test with imshow
    image_path = "data\WhatsApp Image 2025-12-04 at 12.14.17_37b6f944.jpg"
    print(f"Testing with: {image_path}\n")
    test_with_imshow(image_path)
    # else:
    #     # Standard installation check and test
    #     print("Usage: python paddle_ocr.py <image_path>")
    #     print("\nRunning installation check and basic test...\n")
        
    #     if check_installation():
    #         # Create and test with sample image
    #         test_img = create_test_image()
    #         print(f"\nCreated test image: {test_img}")
    #         print("\nRunning basic OCR test...")
            
    #         ocr = ProductionOCR(lang="en", use_gpu=True)
    #         results, ms = ocr.read(test_img)
            
    #         print(f"\n✅ Found {len(results)} text blocks in {ms:.1f}ms")
    #         for r in results:
    #             print(f"   {r.text:<25} {r.confidence:.1%}")
            
    #         # Cleanup
    #         Path(test_img).unlink(missing_ok=True)
            
    #         print("\n" + "=" * 70)
    #         print("✅ ALL TESTS PASSED!")
    #         print("=" * 70)
    #         print("\nTo test with your own image:")
    #         print(f"   python paddle_ocr.py data\WhatsApp Image 2025-12-04 at 12.14.17_37b6f944.jpg")
    #         print("=" * 70)