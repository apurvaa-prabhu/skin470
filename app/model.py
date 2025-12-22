import io
import numpy as np
from PIL import Image
import tensorflow as tf

IMG_SIZE = 224

CLASS_NAMES = [
    "blackheads whiteheads",
    "combination skin",
    "dark spots",
    "dry skin",
    "enlarged pores",
    "fine lines",
    "mild acne",
    "normal",
    "oily skin",
    "redness",
    "under eye circles",
]

_model = None

def _load_model():
    global _model
    if _model is None:
        try:
            print("[INFO] Loading skin_model.keras")
            _model = tf.keras.models.load_model("skin_model.keras")
        except Exception as e:
            print("[WARNING] .keras load failed, trying .h5:", e)
            _model = tf.keras.models.load_model("skin_model_mobilenetv2.h5")
    return _model

def _preprocess(image_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((IMG_SIZE, IMG_SIZE))
    x = np.array(img).astype("float32")
    x = np.expand_dims(x, axis=0)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    return x

def predict_skin(image_bytes: bytes) -> dict:
    model = _load_model()
    x = _preprocess(image_bytes)

    probs = model.predict(x, verbose=0)[0]
    probs = probs.astype(float)

    top_idx = int(np.argmax(probs))
    predicted_class = CLASS_NAMES[top_idx]
    confidence = float(probs[top_idx])

    probabilities = {CLASS_NAMES[i]: float(probs[i]) for i in range(len(CLASS_NAMES))}

    return {
        "predicted_class": predicted_class,
        "confidence": confidence,
        "probabilities": probabilities
    }
