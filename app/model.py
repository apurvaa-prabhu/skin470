"""
Local ResNet-50-based cosmetic skin attribute classifier for inference.
Non-medical cosmetic analysis only.
"""

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import io
from typing import List
from pathlib import Path

# Cosmetic skin attributes for multi-label classification
ATTRIBUTES = [
    "dry_skin",
    "oily_skin",
    "combination_skin",
    "uneven_tone",
    "dullness",
    "enlarged_pores",
    "rough_texture",
    "blackheads_whiteheads",
    "mild_acne",
    "dark_spots",
    "redness",
    "sunburn_tan",
    "fine_lines",
    "under_eye_circles",
    "flakiness",
]

# Device configuration
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Image preprocessing transform (ImageNet normalization)
TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# Global model instance
_model = None


def _load_model():
    """
    Load the ResNet-50 model with multi-label classification head.
    Called once on first inference.
    """
    global _model
    
    if _model is not None:
        return _model
    
    print(f"[INFO] Loading ResNet-50 model on device: {DEVICE}")
    
    # Create ResNet-50 base model
    model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
    
    # Replace final layer with multi-label head
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, len(ATTRIBUTES))
    
    # Load trained weights if available
    model_path = Path("models/skin_resnet_multilabel.pth")
    
    if model_path.exists():
        print(f"[INFO] Loading trained weights from {model_path}")
        try:
            state_dict = torch.load(model_path, map_location=DEVICE)
            model.load_state_dict(state_dict)
            print("[INFO] Successfully loaded trained weights")
        except Exception as e:
            print(f"[WARNING] Could not load trained weights: {e}")
            print("[INFO] Using ImageNet-pretrained ResNet-50 with random classification head")
    else:
        print(f"[WARNING] Model weights not found at {model_path}")
        print("[INFO] Using ImageNet-pretrained ResNet-50 with random classification head")
        print("[INFO] For production, train and save the model to models/skin_resnet_multilabel.pth")
    
    # Set to evaluation mode
    model.eval()
    model.to(DEVICE)
    
    _model = model
    return _model


def analyze_image_bytes(image_bytes: bytes, threshold: float = 0.5) -> List[str]:
    """
    Analyze image bytes and return predicted cosmetic skin attributes.
    
    Args:
        image_bytes: Raw image bytes from uploaded file
        threshold: Probability threshold for attribute detection (0.0 to 1.0)
        
    Returns:
        List of detected attribute names (strings)
        
    Raises:
        Exception: If image cannot be processed
    """
    try:
        # Load model (lazy initialization)
        model = _load_model()
        
        # Open image from bytes
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB (handle RGBA, grayscale, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Apply preprocessing transform
        image_tensor = TRANSFORM(image)
        
        # Add batch dimension
        image_tensor = image_tensor.unsqueeze(0).to(DEVICE)
        
        # Run inference
        with torch.no_grad():
            outputs = model(image_tensor)
            
            # Apply sigmoid to get probabilities for each attribute
            probabilities = torch.sigmoid(outputs)
            
            # Get predictions above threshold
            predictions = (probabilities >= threshold).cpu().numpy()[0]
        
        # Extract attribute names for positive predictions
        detected_attributes = [
            ATTRIBUTES[i] for i, pred in enumerate(predictions) if pred
        ]
        
        print(f"[INFO] Detected {len(detected_attributes)} attributes above threshold {threshold}")
        
        return detected_attributes
        
    except Exception as e:
        print(f"[ERROR] Failed to analyze image: {str(e)}")
        raise Exception(f"Image analysis failed: {str(e)}")


def get_attribute_probabilities(image_bytes: bytes) -> dict:
    """
    Get probability scores for all attributes (optional advanced feature).
    
    Args:
        image_bytes: Raw image bytes from uploaded file
        
    Returns:
        Dictionary mapping attribute names to probability scores
    """
    try:
        model = _load_model()
        
        image = Image.open(io.BytesIO(image_bytes))
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        image_tensor = TRANSFORM(image).unsqueeze(0).to(DEVICE)
        
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.sigmoid(outputs).cpu().numpy()[0]
        
        # Create dictionary of attribute: probability
        result = {
            ATTRIBUTES[i]: float(probabilities[i])
            for i in range(len(ATTRIBUTES))
        }
        
        return result
        
    except Exception as e:
        print(f"[ERROR] Failed to get probabilities: {str(e)}")
        raise Exception(f"Probability extraction failed: {str(e)}")
