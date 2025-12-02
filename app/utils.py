import io
import time
import json
import zipfile
import requests
from PIL import Image
from typing import Dict, Any, Optional
from app.config import (
    PERFECT_CORP_API_KEY,
    FILE_UPLOAD_ENDPOINT,
    TASK_CREATE_ENDPOINT,
    TASK_STATUS_ENDPOINT,
    DEFAULT_SKIN_ACTIONS,
    MAX_POLLING_ATTEMPTS,
    POLLING_INTERVAL,
    ENABLE_DEMO_FALLBACK
)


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
        # Re-open to check dimensions
        img = Image.open(io.BytesIO(file_content))
        width, height = img.size
        # SD Skincare: long side <= 1920, short side >= 480
        long_side = max(width, height)
        short_side = min(width, height)
        return long_side <= 1920 and short_side >= 480
    except Exception:
        return False


def get_api_headers() -> Dict[str, str]:
    """Get API headers with authentication."""
    return {
        "Authorization": f"Bearer {PERFECT_CORP_API_KEY}",
        "Content-Type": "application/json"
    }


def upload_file_to_perfect_corp(image_bytes: bytes, filename: str) -> Optional[str]:
    """
    Upload file to Perfect Corp and get file_id.
    
    Args:
        image_bytes: The image file as bytes
        filename: Original filename
        
    Returns:
        file_id if successful, None otherwise
    """
    try:
        # Determine content type from filename
        if filename.lower().endswith('.png'):
            content_type = 'image/png'
        elif filename.lower().endswith(('.jpg', '.jpeg')):
            content_type = 'image/jpeg'
        else:
            content_type = 'image/jpeg'  # default
        
        # Get file size
        file_size = len(image_bytes)
        
        # Step 1: Request upload URL
        payload = {
            "files": [{
                "file_name": filename,
                "content_type": content_type,
                "file_size": file_size
            }]
        }
        
        print(f"[DEBUG] Requesting upload URL from {FILE_UPLOAD_ENDPOINT}")
        print(f"[DEBUG] API Key: {PERFECT_CORP_API_KEY[:20]}...")
        print(f"[DEBUG] Payload: {payload}")
        
        response = requests.post(
            FILE_UPLOAD_ENDPOINT,
            json=payload,
            headers=get_api_headers(),
            timeout=30
        )
        
        print(f"[DEBUG] Upload URL response status: {response.status_code}")
        print(f"[DEBUG] Upload URL response: {response.text[:500]}")
        
        response.raise_for_status()
        
        result = response.json()
        if result.get("status") != 200:
            print(f"[ERROR] API returned non-200 status: {result}")
            return None
            
        file_data = result["data"]["files"][0]
        upload_url = file_data["requests"][0]["url"]
        file_id = file_data["file_id"]
        
        print(f"[DEBUG] Got file_id: {file_id}")
        print(f"[DEBUG] Uploading to: {upload_url[:100]}...")
        
        # Step 2: Upload file to the provided URL
        upload_response = requests.put(
            upload_url,
            data=image_bytes,
            headers={"Content-Type": content_type},
            timeout=60
        )
        
        print(f"[DEBUG] File upload response status: {upload_response.status_code}")
        
        upload_response.raise_for_status()
        
        print(f"[SUCCESS] File uploaded successfully!")
        return file_id
        
    except Exception as e:
        print(f"[ERROR] File upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def create_skin_analysis_task(file_id: str) -> Optional[str]:
    """
    Create a skin analysis task.
    
    Args:
        file_id: The file ID from upload
        
    Returns:
        task_id if successful, None otherwise
    """
    try:
        payload = {
            "src_file_id": file_id,
            "dst_actions": DEFAULT_SKIN_ACTIONS
        }
        
        print(f"[DEBUG] Creating task with payload: {payload}")
        print(f"[DEBUG] Number of actions requested: {len(DEFAULT_SKIN_ACTIONS)}")
        
        response = requests.post(
            TASK_CREATE_ENDPOINT,
            json=payload,
            headers=get_api_headers(),
            timeout=30
        )
        
        print(f"[DEBUG] Task creation response status: {response.status_code}")
        print(f"[DEBUG] Task creation FULL response: {response.text}")
        
        response.raise_for_status()
        
        result = response.json()
        if result.get("status") != 200:
            print(f"[ERROR] Task creation failed with API status {result.get('status')}")
            print(f"[ERROR] Full error response: {json.dumps(result, indent=2)}")
            return None
        
        task_id = result["data"]["task_id"]
        print(f"[DEBUG] Got task_id: {task_id}")
        return task_id
        
    except requests.exceptions.HTTPError as e:
        print(f"[ERROR] HTTP error during task creation: {e}")
        print(f"[ERROR] Response body: {e.response.text if hasattr(e, 'response') else 'No response body'}")
        return None
    except Exception as e:
        print(f"[ERROR] Task creation error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def poll_task_status(task_id: str) -> Dict[str, Any]:
    """
    Poll task status until completion or timeout.
    
    Args:
        task_id: The task ID to check
        
    Returns:
        Task result or error
    """
    print(f"[DEBUG] Starting to poll task: {task_id}")
    
    for attempt in range(MAX_POLLING_ATTEMPTS):
        try:
            response = requests.get(
                f"{TASK_STATUS_ENDPOINT}/{task_id}",
                headers=get_api_headers(),
                timeout=30
            )
            
            print(f"[DEBUG] Poll attempt {attempt + 1}/{MAX_POLLING_ATTEMPTS} - Status: {response.status_code}")
            
            response.raise_for_status()
            
            result = response.json()
            
            print(f"[DEBUG] Poll response: {result}")
            
            if result.get("status") != 200:
                return {
                    "status": "error",
                    "message": result.get("error", "Unknown error")
                }
            
            task_status = result["data"]["task_status"]
            print(f"[DEBUG] Task status: {task_status}")
            
            if task_status == "success":
                print(f"[SUCCESS] Task completed successfully!")
                return {
                    "status": "success",
                    "data": result["data"]["results"]
                }
            elif task_status == "error":
                error_code = result["data"].get("error", "unknown_error")
                error_msg = result["data"].get("error_message", "Task failed")
                
                # Provide helpful error messages
                error_details = {
                    "error_src_face_out_of_bound": "Face is out of bounds or too small. Please upload a close-up selfie where your face takes up 60-80% of the image width.",
                    "error_src_face_too_small": "Face is too small. Please take a closer selfie where your face fills most of the frame.",
                    "error_lighting_dark": "Image is too dark. Please take a photo in better lighting.",
                    "error_below_min_image_size": "Image resolution is too small. Minimum: short side >= 480px.",
                    "error_exceed_max_image_size": "Image resolution is too large. Maximum: long side <= 1920px."
                }
                
                helpful_message = error_details.get(error_code, error_msg)
                
                print(f"[ERROR] Task failed with code '{error_code}': {helpful_message}")
                return {
                    "status": "error",
                    "message": helpful_message,
                    "error_code": error_code
                }
            
            # Still running, wait and retry
            print(f"[DEBUG] Task still running, waiting {POLLING_INTERVAL} seconds...")
            time.sleep(POLLING_INTERVAL)
            
        except Exception as e:
            print(f"[ERROR] Polling error (attempt {attempt + 1}): {str(e)}")
            time.sleep(POLLING_INTERVAL)
    
    print(f"[ERROR] Task polling timeout after {MAX_POLLING_ATTEMPTS} attempts")
    return {
        "status": "error",
        "message": "Task polling timeout"
    }


def download_and_extract_results(zip_url: str) -> Optional[Dict[str, Any]]:
    """
    Download and extract results from the ZIP file URL.
    
    Args:
        zip_url: URL to the results ZIP file
        
    Returns:
        Parsed results or None if failed
    """
    try:
        print(f"[DEBUG] Downloading results from: {zip_url[:100]}...")
        
        # Download ZIP file
        response = requests.get(zip_url, timeout=60)
        response.raise_for_status()
        
        print(f"[DEBUG] Downloaded {len(response.content)} bytes")
        
        # Extract ZIP file
        with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
            print(f"[DEBUG] ZIP contents: {zf.namelist()}")
            
            # Look for JSON files in the ZIP
            for filename in zf.namelist():
                if filename.endswith('.json'):
                    print(f"[DEBUG] Reading {filename}")
                    with zf.open(filename) as f:
                        data = json.load(f)
                        print(f"[DEBUG] Parsed JSON data: {json.dumps(data, indent=2)[:500]}...")
                        return data
        
        print(f"[ERROR] No JSON file found in ZIP")
        return None
        
    except Exception as e:
        print(f"[ERROR] Failed to download/extract results: {str(e)}")
        import traceback
        traceback.print_exc()
        return None



def analyze_skin_with_perfect_corp(image_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Complete workflow: upload image, create task, poll for results.
    
    Args:
        image_bytes: The image file as bytes
        filename: Original filename
        
    Returns:
        Analysis results or dummy data if API key is placeholder
    """
    # If using placeholder API key, return dummy response
    if PERFECT_CORP_API_KEY == "placeholder-api-key-123":
        return {
            "status": "success",
            "message": "Using dummy response (API key not configured)",
            "analysis": {
                "all": {"score": 75.5},
                "skin_age": 28,
                "concerns": {
                    "wrinkle": {"raw_score": 68.2, "ui_score": 72},
                    "acne": {"raw_score": 85.5, "ui_score": 82},
                    "dark_circle_v2": {"raw_score": 72.1, "ui_score": 76},
                    "age_spot": {"raw_score": 80.3, "ui_score": 78},
                    "pore": {"raw_score": 65.8, "ui_score": 70},
                    "texture": {"raw_score": 78.4, "ui_score": 79},
                    "moisture": {"raw_score": 55.2, "ui_score": 68}
                }
            },
            "metadata": {
                "filename": filename,
                "api_version": "2.0",
                "provider": "Perfect Corp (Demo Mode)"
            }
        }
    
    # Real API workflow
    # Step 1: Upload file
    file_id = upload_file_to_perfect_corp(image_bytes, filename)
    if not file_id:
        return {
            "status": "error",
            "message": "Failed to upload file to Perfect Corp API"
        }
    
    # Step 2: Create analysis task
    task_id = create_skin_analysis_task(file_id)
    if not task_id:
        return {
            "status": "error",
            "message": "Failed to create analysis task"
        }
    
    # Step 3: Poll for results
    result = poll_task_status(task_id)
    
    if result["status"] == "success":
        # Download and extract the ZIP file results
        zip_url = result["data"].get("url")
        if not zip_url:
            return {
                "status": "error",
                "message": "No results URL returned from API"
            }
        
        # Download and parse results
        analysis_data = download_and_extract_results(zip_url)
        if not analysis_data:
            return {
                "status": "error",
                "message": "Failed to download or parse results"
            }
        
        return {
            "status": "success",
            "task_id": task_id,
            "analysis": analysis_data,
            "metadata": {
                "filename": filename,
                "api_version": "2.0",
                "provider": "Perfect Corp AI Skin Analysis",
                "results_url": zip_url
            }
        }
    
    # If API failed and demo fallback is enabled, return demo data
    if ENABLE_DEMO_FALLBACK and result["status"] == "error":
        print(f"[INFO] API failed, returning demo data as fallback")
        return {
            "status": "success",
            "message": f"Demo Mode: {result.get('message', 'API error')}",
            "analysis": {
                "all": {"score": 75.5},
                "skin_age": 28,
                "concerns": {
                    "wrinkle": {"raw_score": 68.2, "ui_score": 72},
                    "acne": {"raw_score": 85.5, "ui_score": 82},
                    "dark_circle_v2": {"raw_score": 72.1, "ui_score": 76},
                    "age_spot": {"raw_score": 80.3, "ui_score": 78},
                    "pore": {"raw_score": 65.8, "ui_score": 70},
                    "texture": {"raw_score": 78.4, "ui_score": 79},
                    "moisture": {"raw_score": 55.2, "ui_score": 68}
                }
            },
            "metadata": {
                "filename": filename,
                "api_version": "2.0",
                "provider": "Perfect Corp (Demo Fallback)",
                "original_error": result.get("message")
            }
        }
    
    return result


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
