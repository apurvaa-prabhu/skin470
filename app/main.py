import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image
from app.model import analyze_image_bytes, get_attribute_probabilities
import io

# Load your trained model
MODEL_PATH = "skin_model.keras"
model = load_model(MODEL_PATH)

IMG_SIZE = (224, 224)   # adjust if your model uses different size

def preprocess_image(img_bytes):
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    img = img.resize(IMG_SIZE)
    img_array = image.img_to_array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def predict_skin(img_bytes):
    processed = preprocess_image(img_bytes)
    preds = model.predict(processed)[0]

    # If you have class names, list them here
    classes = ["class_1", "class_2", "class_3"]  # update with your actual labels

    results = {classes[i]: float(preds[i]) for i in range(len(classes))}
    return results
