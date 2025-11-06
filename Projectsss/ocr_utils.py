"""
ocr_utils.py
Contains functions to preprocess image and call pytesseract.
"""

import os
import re
from typing import Optional

import cv2
import numpy as np

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\TesserC:\Program Files\Tesseract-OCR\tesseract.exe"

import cv2
import numpy as np

# If TESSERACT_CMD is set in environment (example: on Windows), pytesseract.pytesseract.tesseract_cmd = ...
if "TESSERACT_CMD" in os.environ:
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]

def preprocess_image_for_ocr(image_path: str):
    """Read image, convert to gray, denoise, threshold, and return processed image."""
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image not found or unreadable: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Resize to improve OCR for small images
    h, w = gray.shape
    target_w = 1500
    if w < target_w:
        scale = target_w / w
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # Bilateral filter to preserve edges
    gray = cv2.bilateralFilter(gray, 9, 75, 75)

    # Otsu threshold
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Morphological opening to remove noise
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1,1))
    opened = cv2.morphologyEx(th, cv2.MORPH_OPEN, kernel)

    return opened

def extract_text_from_image(image_path: str, lang: Optional[str] = "eng"):
    """
    Return OCR text from image_path after preprocessing.
    """
    processed = preprocess_image_for_ocr(image_path)
    # pytesseract expects BGR/GRAY images or file path; pass image directly
    config = r'--oem 3 --psm 6'  # good general config
    text = pytesseract.image_to_string(processed, lang=lang, config=config)
    # Basic cleanup
    text = re.sub(r"\x0c", "", text)
    return text
