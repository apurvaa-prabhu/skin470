🔬 CS470 Skin Analysis Project


A non-medical cosmetic skin analysis web application developed as part of the CS470 course project.
This system analyzes facial images and predicts cosmetic skin attributes using a MobileNetV2-based deep learning model, deployed through a Flask backend and an interactive browser-based frontend.

⚠️ Important Disclaimer
This project is for educational and cosmetic analysis purposes only.
It is not intended for medical diagnosis or clinical use.

📋 Table of Contents
Features
System Architecture
Quick Start
Project Structure
Backend API
Model Details
Frontend Overview
Development Notes
Limitations
License

✨ Features

🧠 Deep Learning–Based Analysis
MobileNetV2 transfer-learning model trained on labeled skin images

📷 Image Input Options
Upload images or capture photos using a webcam

📊 Confidence Scores
Displays class probabilities and top predictions

⚡ Lightweight & Fast
Optimized for CPU inference and real-time interaction

🌐 REST API Backend
Flask server exposes /predict and /health endpoints

🎨 Interactive Frontend
Clean UI built with HTML, CSS, and vanilla JavaScript

🏗️ System Architecture
┌─────────────────┐         ┌──────────────────┐
│   Frontend UI   │────────▶│   Flask Backend  │
│  (HTML / JS)    │◀────────│   (Port 5000)    │
│  (Port 5500)    │   JSON  │                  │
└─────────────────┘         └─────────┬────────┘
                                      │
                                      ▼
                            ┌──────────────────┐
                            │ MobileNetV2 CNN  │
                            │ 11 Skin Classes  │
                            └──────────────────┘


Tech Stack

Backend: Flask, Flask-CORS

ML Framework: TensorFlow / Keras

Model: MobileNetV2 (transfer learning)

Frontend: HTML, CSS, Vanilla JavaScript

Deployment: Local development / GitHub Codespaces

🚀 Quick Start
1. Clone the Repository
git clone https://github.com/apurvaa-prabhu/skin470.git
cd skin470

2. Backend Setup
cd app
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py


Backend will run at:

http://127.0.0.1:5000

3. Frontend Setup

In a new terminal:

cd frontend
python -m http.server 5500


Open in browser:

http://localhost:5500

📁 Project Structure
skin470/
├── app/
│   ├── app.py            # Flask application
│   ├── model.py          # Model loading & inference
│   ├── utils.py          # Image preprocessing helpers
│   ├── config.py         # Configuration settings
│   └── requirements.txt  # Backend dependencies
│
├── frontend/
│   ├── index.html        # UI layout
│   ├── script.js         # API calls & UI logic
│   └── styles.css        # Styling
│
├── models/
│   ├── skin_model.keras
│   └── skin_model_mobilenetv2.h5
│
├── dataset/              # Training data (not included)
├── README.md
└── LICENSE

🔌 Backend API
GET /health

Health check endpoint.

Response

{ "status": "ok" }

POST /predict

Analyzes an uploaded image.

Request

POST /predict
Content-Type: multipart/form-data
file=<image>


Response

{
  "predicted_class": "oily skin",
  "confidence": 0.86,
  "probabilities": {
    "oily skin": 0.86,
    "dry skin": 0.05,
    "combination skin": 0.04,
    "...": "..."
  }
}

🧠 Model Details

Architecture: MobileNetV2 (ImageNet pretrained)

Training Strategy: Transfer learning with frozen base

Input Size: 224 × 224 RGB images

Output: Softmax over 11 cosmetic skin classes

Skin Classes
blackheads whiteheads
combination skin
dark spots
dry skin
enlarged pores
fine lines
mild acne
normal
oily skin
redness
under eye circles

Training Highlights

~10,600 labeled images

80/20 train–validation split

Achieved ~85% validation accuracy

Optimized for CPU inference

🎨 Frontend Overview

The frontend allows users to:

Upload images from their device

Capture photos using a webcam

View top predictions with confidence bars

Inspect raw JSON output (optional)

The frontend communicates with the backend via:

http://127.0.0.1:5000/predict

🛠️ Development Notes

.keras and .h5 files are binary model artifacts and cannot be opened as text

Browser caching may require hard refresh (Ctrl + Shift + R)

Backend and frontend must run simultaneously

Model loads once and is reused for inference

⚠️ Limitations

Predictions depend heavily on lighting and image quality

Dataset is limited and not clinically validated

Not designed for real-world dermatological use

Single-image inference only (no video stream)

📝 License

This project is licensed under the MIT License.

🎓 Course Information

Course: CS470

Project Type: Final AI System Project

Focus: Model training, deployment, and full-stack integration