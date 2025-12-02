from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from pathlib import Path
from app.model import analyze_image_bytes, get_attribute_probabilities
from app.config import MAX_UPLOAD_SIZE, ALLOWED_EXTENSIONS

app = FastAPI(
    title="AI Skin Analysis API - Local ResNet-50",
    description="Backend API for CS470 skin condition analysis project using local ResNet-50 model",
    version="3.0.0"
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
        "message": "AI Skin Analysis API - Local ResNet-50 Model",
        "version": "3.0.0",
        "provider": "Local PyTorch ResNet-50",
        "note": "Non-medical cosmetic analysis only",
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
        "message": "API is running",
        "provider": "Local ResNet-50 Model"
    }


@app.post("/analyze")
async def analyze_skin_image(file: UploadFile = File(...)):
    """
    Analyze uploaded skin image using local ResNet-50 model.
    
    Workflow:
    1. Validate uploaded image
    2. Run inference through ResNet-50 multi-label classifier
    3. Return detected cosmetic skin attributes
    
    Args:
        file: Uploaded image file (JPG/PNG/WEBP/BMP, max 10MB)
        
    Returns:
        JSON response with detected cosmetic attributes:
        {
            "status": "success",
            "analysis": {
                "attributes": [...],  # list of detected attribute names
                "probabilities": {...}  # optional: attribute -> probability mapping
            },
            "note": "Non-medical cosmetic analysis using our trained ResNet-50 model."
        }
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
                }
            )
        
        # Read file content
        image_bytes = await file.read()
        
        # Validate file size
        if len(image_bytes) > MAX_UPLOAD_SIZE:
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": f"File too large. Maximum size: {MAX_UPLOAD_SIZE / (1024*1024):.0f}MB"
                }
            )
        
        # Run model inference
        try:
            detected_attributes = analyze_image_bytes(image_bytes, threshold=0.5)
            probabilities = get_attribute_probabilities(image_bytes)
            
            return JSONResponse(content={
                "status": "success",
                "analysis": {
                    "attributes": detected_attributes,
                    "probabilities": probabilities,
                    "count": len(detected_attributes)
                },
                "metadata": {
                    "filename": file.filename,
                    "model": "ResNet-50 Multi-Label Classifier",
                    "threshold": 0.5
                },
                "note": "Non-medical cosmetic analysis using our trained ResNet-50 model."
            })
            
        except Exception as model_error:
            return JSONResponse(
                status_code=500,
                content={
                    "status": "error",
                    "message": f"Model inference failed: {str(model_error)}"
                }
            )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"Internal server error: {str(e)}"
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

