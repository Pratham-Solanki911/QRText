"""
Enhanced Code Reader Module
Decodes DataMatrix and QR codes with proper tilted bounding box detection
"""

import cv2
import numpy as np
from typing import Optional, Tuple, List, Dict, Any


def fix_bounding_box(rect, img_shape: Tuple[int, int, int]) -> Optional[Tuple[int, int, int, int]]:
    """
    Fix bounding box coordinates from pylibdmtx (handles bottom-left origin).
    
    Args:
        rect: Rect namedtuple from pylibdmtx (left, top, width, height)
        img_shape: Shape of the image (height, width, channels)
        
    Returns:
        Tuple of (x1, y1, x2, y2) or None if invalid
    """
    h_img, w_img = img_shape[:2]
    
    left, top, width, height = rect.left, rect.top, rect.width, rect.height
    
    # Handle negative dimensions
    if width < 0:
        x1 = left + width
        x2 = left
    else:
        x1 = left
        x2 = left + width
    
    if height < 0:
        y1 = top + height
        y2 = top
    else:
        y1 = top
        y2 = top + height

    # Fix bottom-left origin (pylibdmtx specific)
    flipped_y1 = h_img - y2
    flipped_y2 = h_img - y1
    
    y1 = max(0, min(flipped_y1, h_img))
    y2 = max(0, min(flipped_y2, h_img))
    
    x1 = max(0, min(x1, w_img))
    x2 = max(0, min(x2, w_img))
    
    if x2 <= x1 or y2 <= y1:
        return None
    
    return (x1, y1, x2, y2)


def get_tilted_bbox_from_code(image: np.ndarray, bbox: Tuple[int, int, int, int], 
                               code_type: str = 'DataMatrix') -> Tuple[List[List[int]], bool]:
    """
    Detect if a code region is tilted and get proper bounding box.
    
    Args:
        image: OpenCV image (BGR)
        bbox: Standard bbox (x1, y1, x2, y2)
        code_type: Type of code being detected
        
    Returns:
        Tuple of (bbox_points, is_tilted)
        bbox_points: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        is_tilted: True if rotated significantly
    """
    try:
        x1, y1, x2, y2 = bbox
        padding = 15
        h_img, w_img = image.shape[:2]
        
        # Add padding
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(w_img, x2 + padding)
        y2 = min(h_img, y2 + padding)
        
        # Crop region
        roi = image[y1:y2, x1:x2]
        
        if roi.size == 0:
            return [[bbox[0], bbox[1]], [bbox[2], bbox[1]], 
                    [bbox[2], bbox[3]], [bbox[0], bbox[3]]], False
        
        # Convert to grayscale
        if len(roi.shape) == 3:
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        else:
            gray = roi
        
        # Threshold
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Invert if needed (most codes are dark on light)
        if np.mean(binary) > 127:
            binary = cv2.bitwise_not(binary)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return [[bbox[0], bbox[1]], [bbox[2], bbox[1]], 
                    [bbox[2], bbox[3]], [bbox[0], bbox[3]]], False
        
        # Get largest contour
        largest = max(contours, key=cv2.contourArea)
        
        # Get minimum area rotated rectangle
        rect = cv2.minAreaRect(largest)
        box = cv2.boxPoints(rect)
        box = np.intp(box)  # Use np.intp instead of deprecated np.int0
        
        # Adjust coordinates back to original image
        box[:, 0] += x1
        box[:, 1] += y1
        
        # Check rotation angle
        angle = rect[2]
        
        # Normalize angle to -45 to 45 range
        if angle < -45:
            angle += 90
        
        # Consider tilted if angle is not close to 0 or 90 degrees
        is_tilted = not (abs(angle) < 8 or abs(angle - 90) < 8)
        
        # Convert to list format
        bbox_points = box.tolist()
        
        return bbox_points, is_tilted
        
    except Exception as e:
        print(f"Error in tilted bbox detection: {e}")
        # Return standard bbox
        return [[bbox[0], bbox[1]], [bbox[2], bbox[1]], 
                [bbox[2], bbox[3]], [bbox[0], bbox[3]]], False


def decode_data_matrix(image: np.ndarray, verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Decode DataMatrix codes with tilted bounding box detection.
    
    Args:
        image: OpenCV image (BGR format)
        verbose: Print warnings/errors if True
        
    Returns:
        List of decoded objects with data and bounding boxes
    """
    try:
        from pylibdmtx.pylibdmtx import decode
    except ImportError as e:
        if verbose:
            print(f"  Warning: pylibdmtx not installed. Error: {e}")
        return []
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    decoded_objects = []
    
    try:
        raw_decoded = decode(gray)
        
        for obj in raw_decoded:
            bbox = fix_bounding_box(obj.rect, image.shape)
            
            if bbox is None:
                if verbose:
                    print(f"  Warning: Invalid bbox from pylibdmtx: {obj.rect}")
                continue
            
            # Get tilted bounding box
            tilted_bbox, is_tilted = get_tilted_bbox_from_code(image, bbox, 'DataMatrix')
            
            try:
                data = obj.data.decode("utf-8")
            except:
                data = obj.data.hex()
            
            decoded_objects.append({
                'data': data,
                'bbox': bbox,  # Standard bbox for backwards compatibility
                'tilted_bbox': tilted_bbox,  # New 4-point bbox
                'is_tilted': is_tilted,
                'raw_rect': obj.rect,
                'type': 'DataMatrix'
            })
            
    except Exception as e:
        if verbose:
            print(f"  Error decoding DataMatrix: {e}")
    
    return decoded_objects


def decode_with_pyzbar(image: np.ndarray, verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Decode QR codes and barcodes with tilted bounding box detection.
    
    Args:
        image: OpenCV image (BGR format)
        verbose: Print warnings/errors if True
        
    Returns:
        List of decoded objects with data and bounding boxes
    """
    try:
        from pyzbar.pyzbar import decode
    except ImportError as e:
        if verbose:
            print(f"  Warning: pyzbar not installed. Error: {e}")
        return []
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    decoded_objects = []
    
    try:
        for obj in decode(gray):
            x, y, w, h = obj.rect
            bbox = (x, y, x + w, y + h)
            
            # Get tilted bounding box
            tilted_bbox, is_tilted = get_tilted_bbox_from_code(image, bbox, str(obj.type))
            
            try:
                data = obj.data.decode("utf-8")
            except:
                data = obj.data.hex()
            
            decoded_objects.append({
                'data': data,
                'bbox': bbox,
                'tilted_bbox': tilted_bbox,
                'is_tilted': is_tilted,
                'type': str(obj.type)
            })
            
    except Exception as e:
        if verbose:
            print(f"  Warning: pyzbar error: {e}")
    
    return decoded_objects


def decode_all_codes(image: np.ndarray, 
                     use_datamatrix: bool = True,
                     use_pyzbar: bool = True,
                     verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Decode all types of codes from image using available decoders.
    
    Args:
        image: OpenCV image (BGR format)
        use_datamatrix: Try pylibdmtx for DataMatrix codes
        use_pyzbar: Try pyzbar for QR codes and barcodes
        verbose: Print warnings/errors if True
        
    Returns:
        List of decoded objects with data, bounding boxes, and types
    """
    all_codes = []
    
    if use_datamatrix:
        datamatrix_codes = decode_data_matrix(image, verbose=verbose)
        all_codes.extend(datamatrix_codes)
    
    if use_pyzbar:
        pyzbar_codes = decode_with_pyzbar(image, verbose=verbose)
        all_codes.extend(pyzbar_codes)
    
    return all_codes


def crop_code_region(image: np.ndarray, 
                     bbox: Tuple[int, int, int, int], 
                     padding: int = 15) -> Optional[np.ndarray]:
    """
    Crop the code region from image.
    
    Args:
        image: OpenCV image
        bbox: Bounding box (x1, y1, x2, y2)
        padding: Padding around the code
        
    Returns:
        Cropped image or None if invalid
    """
    h_img, w_img = image.shape[:2]
    x1, y1, x2, y2 = bbox
    
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(w_img, x2 + padding)
    y2 = min(h_img, y2 + padding)
    
    crop_img = image[y1:y2, x1:x2]
    
    if crop_img.size == 0:
        return None
    
    return crop_img


def decode_from_file(image_path: str,
                     use_datamatrix: bool = True,
                     use_pyzbar: bool = True,
                     verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Convenience function to decode codes directly from an image file.
    
    Args:
        image_path: Path to the image file
        use_datamatrix: Try pylibdmtx for DataMatrix codes
        use_pyzbar: Try pyzbar for QR codes and barcodes
        verbose: Print warnings/errors if True
        
    Returns:
        List of decoded objects with data, bounding boxes, and types
    """
    image = cv2.imread(image_path)
    
    if image is None:
        if verbose:
            print(f"  Error: Could not read image: {image_path}")
        return []
    
    return decode_all_codes(image, use_datamatrix, use_pyzbar, verbose)


def draw_detections(image: np.ndarray, codes: List[Dict[str, Any]], 
                    use_tilted: bool = True) -> np.ndarray:
    """
    Draw detection boxes on image.
    
    Args:
        image: OpenCV image
        codes: List of detected codes
        use_tilted: Use tilted bboxes if available
        
    Returns:
        Image with drawn detections
    """
    img_copy = image.copy()
    
    for code in codes:
        # Choose bbox type
        if use_tilted and 'tilted_bbox' in code:
            pts = np.array(code['tilted_bbox'], dtype=np.int32)
            color = (0, 255, 0) if code.get('is_tilted') else (0, 255, 255)
        else:
            bbox = code['bbox']
            pts = np.array([[bbox[0], bbox[1]], [bbox[2], bbox[1]], 
                          [bbox[2], bbox[3]], [bbox[0], bbox[3]]], dtype=np.int32)
            color = (0, 255, 255)
        
        # Draw polygon
        cv2.polylines(img_copy, [pts], True, color, 3)
        
        # Draw label
        x, y = pts[0]
        label = f"{code['type']}: {code['data'][:30]}"
        cv2.putText(img_copy, label, (x, y - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Mark rotation point for tilted codes
        if code.get('is_tilted'):
            cv2.circle(img_copy, tuple(pts[0]), 8, (255, 0, 255), -1)
    
    return img_copy


if __name__ == "__main__":
    import os
    
    test_image = "test_code.png"
    
    if os.path.exists(test_image):
        print(f"Decoding codes from: {test_image}")
        codes = decode_from_file(test_image)
        
        if codes:
            for i, code in enumerate(codes):
                print(f"\nCode #{i+1}:")
                print(f"  Type: {code['type']}")
                print(f"  Data: {code['data']}")
                print(f"  BBox: {code['bbox']}")
                print(f"  Tilted: {code.get('is_tilted', False)}")
                if 'tilted_bbox' in code:
                    print(f"  Tilted BBox: {code['tilted_bbox']}")
            
            # Draw and save
            image = cv2.imread(test_image)
            result = draw_detections(image, codes)
            cv2.imwrite("detected_codes.png", result)
            print(f"\nSaved visualization to: detected_codes.png")
        else:
            print("No codes found.")
    else:
        print(f"Test image not found: {test_image}")
        
        # Try any image in current directory
        images = [f for f in os.listdir('.') if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if images:
            print(f"\nTesting with: {images[0]}")
            codes = decode_from_file(images[0])
            
            if codes:
                for i, code in enumerate(codes):
                    print(f"\nCode #{i+1}: {code['type']}")
                    print(f"  Data: {code['data']}")
                    print(f"  Tilted: {code.get('is_tilted', False)}")
            else:
                print("No codes found.")