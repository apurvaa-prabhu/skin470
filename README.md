# 🔬 CS470 Skin Analysis Project

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green.svg)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.1.0-red.svg)](https://pytorch.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A **non-medical cosmetic skin analysis application** powered by ResNet-50 deep learning model, designed for CS470 course project. The system analyzes facial images to detect 15 cosmetic skin attributes with confidence scores.

> ⚠️ **Important**: This project is for **educational and cosmetic analysis purposes only**. Not intended for medical diagnosis.

---

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Setup for Team Members](#setup-for-team-members)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Model Details](#model-details)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## ✨ Features

- **🤖 AI-Powered Analysis**: ResNet-50 multi-label classifier for 15 cosmetic skin attributes
- **📸 Webcam Support**: Capture images directly from your camera
- **📤 File Upload**: Support for JPG, PNG, WEBP, and BMP formats (max 10MB)
- **📊 Detailed Results**: Probability scores for all attributes with visual confidence bars
- **🎯 Configurable Threshold**: Adjust detection sensitivity (default: 50%)
- **⚡ Real-time Inference**: Fast predictions using PyTorch CPU inference
- **🌐 RESTful API**: Clean FastAPI backend with OpenAPI documentation
- **🎨 Modern UI**: Responsive vanilla JavaScript frontend

---

## 🏗️ Architecture

```
┌─────────────────┐         ┌──────────────────┐
│   Frontend UI   │────────▶│  FastAPI Backend │
│  (Vanilla JS)   │◀────────│   (Port 8000)    │
│  (Port 5500)    │   JSON  │                  │
└─────────────────┘         └─────────┬────────┘
                                      │
                                      ▼
                            ┌──────────────────┐
                            │  ResNet-50 Model │
                            │  (Multi-label)   │
                            │  15 Attributes   │
                            └──────────────────┘
```

**Tech Stack**:

- **Backend**: FastAPI 0.104.1, Uvicorn 0.24.0, Python 3.11
- **ML Framework**: PyTorch 2.1.0 (CPU), torchvision 0.16.0
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Infrastructure**: GitHub Codespaces with devcontainer

---

## 🚀 Quick Start

### Prerequisites

- GitHub account with Codespaces access
- Modern web browser (Chrome, Firefox, Edge, Safari)

### 1. Open in Codespaces

**⚠️ Important: Switch to `apurvaap/testing` branch before opening Codespace!**

```bash
# On GitHub:
1. Go to repository: https://github.com/apurvaa-prabhu/skin470
2. Click "Code" → "Codespaces" → "New codespace"
3. BEFORE creating: Click branch dropdown and select "apurvaap/testing"
4. Now create the Codespace
```

### 2. Start the Application

Once Codespace is ready:

```bash
# Single command to start both servers
bash start.sh
```

This will:

- ✅ Start backend server on port 8000
- ✅ Start frontend server on port 5500
- ✅ Display access URLs

### 3. Set Port Visibility

**Important**: Manually set port visibility to **public** for external access:

1. Open the **PORTS** tab (bottom panel)
2. Find port `8000` → Right-click → Change Port Visibility → **Public**
3. Find port `5500` → Right-click → Change Port Visibility → **Public**

> 💡 This is a one-time step per Codespace session due to GitHub security policies.

### 4. Access the Application

- **Frontend**: Click the globe icon next to port 5500
- **Backend API Docs**: Click the globe icon next to port 8000, then add `/docs` to URL

---

## 👥 Setup for Team Members

### Option A: Use Existing Codespace (Recommended)

1. **Clone the repository**:

   ```bash
   git clone https://github.com/apurvaa-prabhu/skin470.git
   cd skin470
   ```

2. **Switch to the correct branch**:

   ```bash
   git checkout apurvaap/testing
   ```

3. **Open in GitHub Codespaces**:

   - Press `.` (period key) to open in github.dev
   - Or click "Code" → "Open with Codespaces"

4. **Install dependencies** (auto-installed via devcontainer):

   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:

   ```bash
   bash start.sh
   ```

6. **Set ports to public** (see Quick Start step 3)

### Option B: Local Development

```bash
# Clone and setup
git clone https://github.com/apurvaa-prabhu/skin470.git
cd skin470
git checkout apurvaap/testing  # ⚠️ Important: switch branch!

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &

# Start frontend (in new terminal)
cd frontend
python3 -m http.server 5500 &

# Access at http://localhost:5500
```

---

## 📁 Project Structure

```
skin470/
├── .devcontainer/          # GitHub Codespaces configuration
│   ├── devcontainer.json   # Container setup with Python 3.11
│   └── Dockerfile          # (if custom image needed)
├── .github/
│   └── workflows/          # GitHub Actions workflows
├── app/                    # Backend application
│   ├── main.py            # FastAPI app with /analyze endpoint
│   ├── model.py           # ResNet-50 inference engine
│   ├── config.py          # Configuration (ports, file limits)
│   └── utils.py           # Helper functions
├── frontend/               # Frontend web application
│   ├── index.html         # Main UI
│   └── script.js          # API client & UI logic
├── models/                 # Model weights directory
│   ├── README.md          # Model documentation
│   └── skin_resnet_multilabel.pth  # (trained weights - not in repo)
├── dataset/                # Training data (not in repo)
├── requirements.txt        # Python dependencies
├── start.sh               # Startup script for both servers
├── set_ports_public.sh    # Port configuration helper
├── LICENSE                # MIT License
└── README.md              # This file
```

---

## 🔌 API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints

#### 1. **POST /analyze** - Analyze Image

Analyzes an uploaded image for skin attributes.

**Request**:

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@image.jpg"
```

**Response** (200 OK):

```json
{
  "status": "success",
  "analysis": {
    "attributes": ["oily_skin", "enlarged_pores", "fine_lines"],
    "probabilities": {
      "oily_skin": 0.65,
      "dry_skin": 0.6,
      "enlarged_pores": 0.58,
      "fine_lines": 0.55,
      "combination_skin": 0.52,
      "uneven_tone": 0.48
      // ... all 15 attributes
    }
  },
  "metadata": {
    "model": "ResNet-50 Multi-Label Classifier",
    "filename": "image.jpg",
    "threshold": 0.5
  },
  "note": "Non-medical cosmetic analysis using our trained ResNet-50 model."
}
```

#### 2. **GET /health** - Health Check

```bash
curl http://localhost:8000/health
```

Response:

```json
{
  "status": "healthy",
  "model_loaded": true
}
```

#### 3. **GET /** - Welcome Message

Root endpoint with API information.

### Interactive API Docs

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🧠 Model Details

### Architecture

- **Base Model**: ResNet-50 (pretrained on ImageNet)
- **Classification Head**: Linear layer (2048 → 15)
- **Output**: Multi-label sigmoid probabilities
- **Image Size**: 224×224 pixels
- **Normalization**: ImageNet mean/std

### Detected Attributes (15)

1. **Skin Type**: dry_skin, oily_skin, combination_skin
2. **Texture**: uneven_tone, dullness, enlarged_pores, rough_texture
3. **Blemishes**: blackheads_whiteheads, mild_acne, dark_spots
4. **Conditions**: redness, sunburn_tan, flakiness
5. **Aging**: fine_lines, under_eye_circles

### Threshold System

- **Default**: 0.5 (50% confidence)
- Attributes ≥ threshold: Counted as "detected" (✓)
- Attributes < threshold: Shown but not counted as detected
- **All 15 attributes** are analyzed regardless of threshold

### Model Files

The trained model weights (`skin_resnet_multilabel.pth`) are not included in the repository due to size. Team members should:

1. Request weights from project owner
2. Place in `models/` directory
3. Model will lazy-load on first inference

> ⚠️ **Note**: Current deployment uses random initialization for demonstration. Predictions are not accurate until trained weights are loaded.

---

## 💻 Development

### Environment Variables

Configure ports via environment variables:

```bash
# Custom ports
BACKEND_PORT=9000 FRONTEND_PORT=6000 bash start.sh
```

### Configuration Files

**app/config.py**:

```python
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "5500"))
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
```

### Making Code Changes

```bash
# Backend changes auto-reload (uvicorn --reload)
# Edit files in app/

# Frontend changes
# Edit files in frontend/
# Refresh browser to see changes
```

### Stopping Servers

```bash
# Option 1: Press Ctrl+C in terminal running start.sh

# Option 2: Kill processes manually
pkill -f uvicorn && pkill -f 'python3 -m http.server'
```

---

## 🐛 Troubleshooting

### Issue: NumPy Version Error

**Error**: `A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`

**Solution**:

```bash
pip install 'numpy<2.0.0' --force-reinstall
```

### Issue: Port Already in Use

**Error**: `Address already in use`

**Solution**:

```bash
# Kill existing servers
pkill -f uvicorn
pkill -f 'python3 -m http.server'

# Restart
bash start.sh
```

### Issue: Ports Not Public

**Problem**: Can't access from external URL

**Solution**: Manually set port visibility in PORTS tab (see Quick Start step 3). This is required each session due to GitHub Codespaces security policy.

### Issue: Model Not Loading

**Error**: `Model weights not found`

**Solution**:

1. Ensure `models/skin_resnet_multilabel.pth` exists
2. Or continue with random initialization for testing

### Issue: CORS Errors

**Problem**: Frontend can't connect to backend

**Solution**:

- Ensure both ports are public
- Check frontend console for correct backend URL
- Try accessing with `?backendPort=8000` parameter

---

## 🤝 Contributing

### Branch Strategy

- **main**: Stable production code
- **apurvaap/testing**: Active development branch ⚠️ (use this!)
- Feature branches: `feature/<name>`

### Workflow

1. **Switch to testing branch**: `git checkout apurvaap/testing`
2. **Create feature branch**: `git checkout -b feature/my-feature`
3. **Make changes and test**
4. **Commit**: `git commit -m "feat: add new feature"`
5. **Push**: `git push origin feature/my-feature`
6. **Open PR** to `apurvaap/testing` branch

### Code Style

- Python: Follow PEP 8
- JavaScript: Use semicolons, 4-space indentation
- Add comments for complex logic
- Update README if adding features

---

## 📊 Performance Notes

- **Inference Time**: ~200-500ms per image (CPU)
- **Memory Usage**: ~500MB (model loaded)
- **Max Image Size**: 10MB
- **Supported Formats**: JPG, PNG, WEBP, BMP
- **Concurrent Requests**: Supported via async FastAPI

---

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Team

- **Project Owner**: [apurvaa-prabhu](https://github.com/apurvaa-prabhu)
- **Course**: CS470
- **Institution**: [Your Institution]
- **Year**: 2025

---

## 📧 Support

For questions or issues:

1. Check [Troubleshooting](#troubleshooting) section
2. Open an issue on GitHub
3. Contact team members

---

## 🎯 Roadmap

- [ ] Train model on actual skin dataset
- [ ] Add real-time video analysis
- [ ] Implement skin concern recommendations
- [ ] Add before/after comparison
- [ ] Support batch image processing
- [ ] Deploy backend to cloud (Render/Railway)
- [ ] Add user authentication
- [ ] Create mobile app version

---

**Made with ❤️ for CS470 Course Project**
