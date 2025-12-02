import os

# Server Configuration
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "5500"))
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
MAX_POLLING_ATTEMPTS = 60  # Maximum number of polling attempts
POLLING_INTERVAL = 2  # Seconds between polling attempts

# Fallback Mode - Return demo data if API fails
ENABLE_DEMO_FALLBACK = True  # Set to False to show real errors only

# Perfect Corp AI Skin Analysis API Configuration (deprecated but kept for reference)
PERFECT_CORP_API_KEY = os.getenv("PERFECT_CORP_API_KEY", "sk-yaZaR0RZAGhdpjMEqismXzarYpnNMeRsd87bryO6WwggEAO2_6BbzUvK5vWfpPLb")
PERFECT_CORP_BASE_URL = "https://yce-api-01.perfectcorp.com/s2s/v2.0"

# API Endpoints
FILE_UPLOAD_ENDPOINT = f"{PERFECT_CORP_BASE_URL}/file/skin-analysis"
TASK_CREATE_ENDPOINT = f"{PERFECT_CORP_BASE_URL}/task/skin-analysis"
TASK_STATUS_ENDPOINT = f"{PERFECT_CORP_BASE_URL}/task/skin-analysis"

# Skin Analysis Actions (SD - Standard Definition)
DEFAULT_SKIN_ACTIONS = [
    "wrinkle",
    "acne",
    "dark_circle_v2",
    "age_spot",
    "pore",
    "texture",
    "moisture"
]
