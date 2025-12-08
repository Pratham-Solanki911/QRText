"""
Code Reader Module
Decodes DataMatrix and QR codes from images using pylibdmtx and pyzbar.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, List, Dict, Any


def fix_bounding_box(rect, img_shape: Tuple[int, int, int]) -> Optional[Tuple[int, int, int, int]]:
    """
    Fix bounding box coordinates from pylibdmtx.
    
    pylibdmtx sometimes returns negative width/height or inverted coordinates.
    This function normalizes them to valid crop coordinates.
    
    Args:
        rect: Rect namedtuple from pylibdmtx (left, top, width, height)
        img_shape: Shape of the image (height, width, channels)
        
    Returns:
        Tuple of (x1, y1, x2, y2) or None if invalid
    """
    h_img, w_img = img_shape[:2]
    
    left, top, width, height = rect.left, rect.top, rect.width, rect.height
    
    # Check for negative dimensions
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

    # ---------------------------------------------------------
    # FIX: pylibdmtx often returns coordinates from BOTTOM-LEFT.
    # We need to test if the "standard" bbox looks valid or if 
    # we need to flip it.
    # But usually, it is consistently from bottom-left for libdmtx.
    # We will assume bottom-left origin for the 'top' value.
    # Real Top = Image Height - (Reported Top + Height)
    # ---------------------------------------------------------
    
    # Try the flipped Y
    # Note: rect.top in pylibdmtx is often 'y' in math coordinates (up from bottom)
    # So y_img = h_img - (y_lib + h_lib) is one interpretation, 
    # or y_img = h_img - y_lib is the top edge?
    # Standard libdmtx: (0,0) is top-left usually, but some builds map it to bottom-left.
    # If the user says "not accurate at all", it is highly likely the bottom-left issue.
    
    # Let's perform the flip: y_new = h_img - y_old - height (if height is positive)
    # We'll use the already calculated y1, y2 (which are top, bottom in local coords)
    # and flip them relative to the image height.
    
    # Current y1 is 'top', y2 is 'bottom' (y1 < y2)
    # Flipped: new_y1 = h_img - y2
    #          new_y2 = h_img - y1
    
    flipped_y1 = h_img - y2
    flipped_y2 = h_img - y1
    
    # We replace y1, y2 with flipped versions
    y1 = max(0, min(flipped_y1, h_img))
    y2 = max(0, min(flipped_y2, h_img))
    
    # Sanity check: if the flipped box is completely invalid (e.g. out of bounds before clamping),
    # we might want to revert. But let's trust the flip for now as requested.
    
    x1 = max(0, min(x1, w_img))
    x2 = max(0, min(x2, w_img))
    
    if x2 <= x1 or y2 <= y1:
        return None
    
    return (x1, y1, x2, y2)


def decode_data_matrix(image: np.ndarray, verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Decode DataMatrix codes from image using pylibdmtx.
    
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
            print(f"  Warning: pylibdmtx not installed or dll missing. Error: {e}")
            print("  Try: pip install pylibdmtx")
            # Create a dummy Exception to print traceback if needed, but error message usually enough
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
            
            try:
                data = obj.data.decode("utf-8")
            except:
                data = obj.data.hex()
            
            decoded_objects.append({
                'data': data,
                'bbox': bbox,
                'raw_rect': obj.rect,
                'type': 'DataMatrix'
            })
            
    except Exception as e:
        if verbose:
            print(f"  Error decoding DataMatrix: {e}")
    
    return decoded_objects


def decode_with_pyzbar(image: np.ndarray, verbose: bool = True) -> List[Dict[str, Any]]:
    """
    Decode QR codes and barcodes from image using pyzbar.
    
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
            print(f"  Warning: pyzbar not installed or dll missing. Error: {e}")
            print("  Try: pip install pyzbar")
        return []
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    decoded_objects = []
    
    try:
        for obj in decode(gray):
            x, y, w, h = obj.rect
            
            try:
                data = obj.data.decode("utf-8")
            except:
                data = obj.data.hex()
            
            decoded_objects.append({
                'data': data,
                'bbox': (x, y, x + w, y + h),
                'type': obj.type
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


def crop_and_save_code(image: np.ndarray, 
                       bbox: Tuple[int, int, int, int], 
                       output_path: str, 
                       padding: int = 15) -> bool:
    """
    Crop the code region from image and save it.
    
    Args:
        image: OpenCV image
        bbox: Bounding box (x1, y1, x2, y2)
        output_path: Path to save cropped image
        padding: Padding around the code
        
    Returns:
        True if successful, False otherwise
    """
    crop_img = crop_code_region(image, bbox, padding)
    
    if crop_img is None:
        print("  Error: Cropped area is empty.")
        return False
    
    cv2.imwrite(output_path, crop_img)
    return True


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
        else:
            print("No codes found.")
    else:
        print(f"Test image not found: {test_image}")
        
        jpg_files = [f for f in os.listdir('.') if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if jpg_files:
            print(f"\nFound images: {jpg_files[:5]}")
            print(f"Testing with: {jpg_files[0]}")
            codes = decode_from_file(jpg_files[0])
            
            if codes:
                for i, code in enumerate(codes):
                    print(f"\nCode #{i+1}: {code['type']} -> {code['data']}")
            else:
                print("No codes found.")
        else:
            print("No images found in current directory.")