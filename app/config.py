import os

# SkinGPT API Configuration
SKINGPT_API_KEY = os.getenv("SKINGPT_API_KEY", "placeholder-api-key-123")
SKINGPT_API_URL = os.getenv("SKINGPT_API_URL", "https://api.skingpt.example.com/v1/analyze")

# Server Configuration
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}
