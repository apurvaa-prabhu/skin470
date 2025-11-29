from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from pathlib import Path
from app.utils import validate_image, call_skingpt_api, format_error_response
from app.config import MAX_UPLOAD_SIZE, ALLOWED_EXTENSIONS

app = FastAPI(
    title="SkinGPT Analysis API",
    description="Backend API for CS470 skin condition analysis project",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "SkinGPT Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "/analyze": "POST - Upload and analyze skin image",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "API is running"
    }


@app.post("/analyze")
async def analyze_skin_image(file: UploadFile = File(...)):
    """
    Analyze uploaded skin image using SkinGPT API.
    
    Args:
        file: Uploaded image file
        
    Returns:
        JSON response with analysis results
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Validate file size
        if len(file_content) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {MAX_UPLOAD_SIZE / (1024*1024)}MB"
            )
        
        # Validate image format
        if not validate_image(file_content):
            raise HTTPException(
                status_code=400,
                detail="Invalid image file. Please upload a valid image."
            )
        
        # Call SkinGPT API
        result = call_skingpt_api(file_content, file.filename)
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        error_response = format_error_response(
            f"Internal server error: {str(e)}",
            500
        )
        return JSONResponse(content=error_response, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
