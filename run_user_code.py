import os
import cv2
from code_reader import decode_from_file
from paddle_ocr import ProductionOCR
import numpy as np
def run_test():
    test_folder = "test_img"
    output_folder = "results_code_reader"
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    if not os.path.exists(test_folder):
        print(f"Folder {test_folder} not found")
        return

    images = [f for f in os.listdir(test_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    print(f"Found {len(images)} images in {test_folder}")
    
    # Initialize OCR (lazy load)
    print("Initializing OCR engine...")
    ocr = ProductionOCR.get_instance()
    
    
    for img_file in images:
        img_path = os.path.join(test_folder, img_file)
        print(f"\nProcessing {img_file}...")
        
        codes = decode_from_file(img_path)
        
        # OCR Read
        ocr_results, ms = ocr.read(img_path)
        print(f"  OCR: Found {len(ocr_results)} text blocks in {ms:.1f}ms")

        if codes or ocr_results:
            # Load image ONCE to draw on
            img = cv2.imread(img_path)
            
            if codes:
                print(f"  ✓ Found {len(codes)} code(s)")
                for i, code in enumerate(codes):
                    print(f"    #{i+1}: Type={code['type']}, Data={code['data']}")
                    
                    # Draw box for Code (Green)
                    x1, y1, x2, y2 = code['bbox']
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    
                    # Draw text for Code
                    label = f"{code['type']}: {code['data']}"
                    cv2.putText(img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw OCR results (Blue)
            for r in ocr_results:
                # bbox is [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                pts = np.array(r.bbox).astype(np.int32)
                cv2.polylines(img, [pts], True, (255, 0, 0), 2)
                
                # Draw text for OCR
                x1, y1 = int(r.bbox[0][0]), int(r.bbox[0][1])
                cv2.putText(img, r.text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
                print(f"    Texts: {r.text} ({r.confidence:.1%})")

            # Save result
            out_path = os.path.join(output_folder, f"result_{img_file}")
            cv2.imwrite(out_path, img)
            print(f"  Saved to {out_path}")
        else:
            print("  ✗ No codes or text found")

if __name__ == "__main__":
    run_test()
