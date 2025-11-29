import io
import requests
from PIL import Image
from typing import Dict, Any
from app.config import SKINGPT_API_KEY, SKINGPT_API_URL, ALLOWED_EXTENSIONS


def validate_image(file_content: bytes) -> bool:
    """
    Validate that the uploaded file is a valid image.
    
    Args:
        file_content: The raw bytes of the uploaded file
        
    Returns:
        True if valid image, False otherwise
    """
    try:
        img = Image.open(io.BytesIO(file_content))
        img.verify()
        return True
    except Exception:
        return False


def call_skingpt_api(image_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Send image to SkinGPT API for analysis.
    
    Args:
        image_bytes: The image file as bytes
        filename: Original filename
        
    Returns:
        JSON response from the API or dummy data if API key is placeholder
    """
    # If using placeholder API key, return dummy response
    if SKINGPT_API_KEY == "placeholder-api-key-123":
        return {
            "status": "success",
            "message": "Using dummy response (API key not configured)",
            "analysis": {
                "condition": "Benign Nevus (Mole)",
                "confidence": 0.87,
                "description": "A common type of skin growth that is typically harmless.",
                "recommendations": [
                    "Monitor for changes in size, shape, or color",
                    "Use sunscreen regularly",
                    "Consult a dermatologist if concerned"
                ],
                "severity": "low",
                "timestamp": "2025-11-29T12:00:00Z"
            },
            "metadata": {
                "filename": filename,
                "api_version": "1.0",
                "model": "SkinGPT-v2"
            }
        }
    
    # Real API call
    try:
        files = {"image": (filename, image_bytes, "image/jpeg")}
        headers = {
            "Authorization": f"Bearer {SKINGPT_API_KEY}"
        }
        
        response = requests.post(
            SKINGPT_API_URL,
            files=files,
            headers=headers,
            timeout=30
        )
        
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"API request failed: {str(e)}",
            "error_type": type(e).__name__
        }


def format_error_response(message: str, status_code: int = 400) -> Dict[str, Any]:
    """
    Format error response in consistent structure.
    
    Args:
        message: Error message
        status_code: HTTP status code
        
    Returns:
        Formatted error dictionary
    """
    return {
        "status": "error",
        "message": message,
        "code": status_code
    }
