# 🔬 CS470 Skin Analysis Project

A **non-medical cosmetic skin analysis web application** developed as part of the **CS470 course project**.  
This project demonstrates an **end-to-end AI system**, integrating a trained deep learning model with a backend API and a browser-based frontend.

The system analyzes facial images and predicts **cosmetic skin attributes** with confidence scores, allowing users to upload images or capture photos using a webcam.

> ⚠️ **Disclaimer**  
> This project is intended **only for educational and cosmetic analysis purposes**.  
> It is **not a medical tool** and should not be used for diagnosis or treatment.

---

## 📌 Features

- 🧠 **Deep Learning Model**  
  MobileNetV2-based image classifier using transfer learning

- 📷 **Image Input Options**  
  Upload an image or capture one using a webcam

- 📊 **Prediction Confidence Scores**  
  Displays softmax probabilities for all classes

- ⚡ **Lightweight & Fast**  
  Optimized for CPU inference and interactive use

- 🌐 **Flask Backend API**  
  Handles image uploads and model inference

- 🎨 **Interactive Frontend**  
  Built with HTML, CSS, and vanilla JavaScript

---

## 🏗️ System Architecture

**Backend Setup (Flask)**
cd app
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py

**Backend will run at**
Backend will run at


**Frontend Setup**

**Open a new terminal:**

cd frontend
python -m http.server 5500

**Then open in your browser:**
http://localhost:5500

🧠 Model Details

Architecture: MobileNetV2 (ImageNet pretrained)

Training Strategy: Transfer learning (frozen base model)

Input Size: 224 × 224 RGB images

Output: Softmax probabilities over 11 cosmetic classes

Framework: TensorFlow / Keras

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

🎨 Frontend Overview

The frontend allows users to:

Upload images from their device

Capture photos using a webcam

View top predictions and confidence bars

Inspect raw JSON output for transparency

The frontend communicates with the backend via:

http://127.0.0.1:5000/predict

⚠️ Limitations

Model performance depends on lighting and image quality

Dataset is limited and not clinically validated

Not suitable for medical or dermatological use

Designed for single-image inference only

📝 License

This project is licensed under the MIT License.

🎓 Course Information

Course: CS470

Project Type: AI System / Final Project

Focus: Model training, backend integration, and frontend interaction

