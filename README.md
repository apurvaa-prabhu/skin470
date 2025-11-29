# SkinGPT CS470 Project

A skin condition analysis web application built with FastAPI backend and vanilla JavaScript frontend. This project runs entirely in GitHub Codespaces and uses dummy data to simulate SkinGPT API responses.

## 🚀 Quick Start for Team Members

### 1. Open in GitHub Codespaces
- Click the green "Code" button on the GitHub repo
- Select "Codespaces" → "Create codespace on main"
- Wait for the container to build

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the Backend Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be running at `http://localhost:8000`

### 4. Open the Frontend
- Right-click on `frontend/index.html`
- Select "Open with Live Server" (if installed)
- OR open the file directly in your browser
- OR run: `python3 -m http.server 5500 --directory frontend`

### 5. Test the Application
- Upload any image file (JPG, PNG, etc.)
- Click "Analyze Skin"
- View the dummy analysis results

## 📁 Project Structure

```
/app/
    main.py          # FastAPI backend with /analyze endpoint
    utils.py         # Image validation and API call logic
    config.py        # Configuration (API key, URL)
/frontend/
    index.html       # Web interface with image upload
    script.js        # Frontend logic for API calls
/dataset/
    README.md        # Dataset placeholder
/.devcontainer/
    devcontainer.json # Codespaces configuration
requirements.txt     # Python dependencies
```

## 🔌 API Endpoints

### `POST /analyze`
Upload an image for skin condition analysis.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Image file

**Response:**
```json
{
  "status": "success",
  "analysis": {
    "condition": "Benign Nevus (Mole)",
    "confidence": 0.87,
    "description": "A common type of skin growth...",
    "recommendations": [...]
  }
}
```

### `GET /health`
Health check endpoint.

## ⚙️ Configuration

The project uses **dummy data by default**. To connect to a real SkinGPT API:

1. Edit `app/config.py`
2. Update these values:
   ```python
   SKINGPT_API_KEY = "your-actual-api-key"
   SKINGPT_API_URL = "https://actual-api-url.com/analyze"
   ```

## 🧪 Features

- ✅ Image upload and validation
- ✅ FastAPI REST API with CORS support
- ✅ Responsive frontend interface
- ✅ Dummy data simulation (no API key required)
- ✅ Real-time image preview
- ✅ JSON response display
- ✅ File size and type validation

## 📦 Dependencies

- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `python-multipart` - File upload support
- `requests` - HTTP client for API calls
- `pillow` - Image processing

## 📝 License

MIT License - See LICENSE file for details