from pathlib import Path

import numpy as np
from flask import Blueprint, jsonify, request
from PIL import Image, ImageOps, UnidentifiedImageError
from tensorflow.keras.models import load_model
from api.face_preprocessing import largest_face_crop

emotion_bp = Blueprint("emotion", __name__)
MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "emotion_model.h5"
EMOTION_LABELS = ["Angry", "Disgust", "Fear", "Happy", "Neutral", "Sad", "Surprise"]

model = load_model(MODEL_PATH, compile=False) if MODEL_PATH.is_file() else None


@emotion_bp.post("/predict")
def predict_emotion():
    if model is None:
        return jsonify(error="Emotion model file is missing."), 503
    image_file = request.files.get("image")
    if image_file is None:
        return jsonify(error="Upload a face image using the 'image' field."), 400

    try:
        with Image.open(image_file.stream) as source:
            gray = np.asarray(ImageOps.exif_transpose(source).convert("L"))
    except (UnidentifiedImageError, OSError):
        return jsonify(error="The uploaded file is not a supported image."), 400

    try:
        face_crop = largest_face_crop(gray)
    except RuntimeError as error:
        return jsonify(error=str(error)), 500
    if face_crop is None:
        return jsonify(error="No face detected. Try a brighter, front-facing photo."), 422

    face_image = Image.fromarray(face_crop).resize(
        (48, 48), Image.Resampling.BILINEAR
    )
    pixels = np.asarray(face_image, dtype=np.float32) / 255.0
    model_input = np.expand_dims(pixels, axis=(0, -1))
    scores = np.asarray(model.predict(model_input, verbose=0))[0]
    class_index = int(np.argmax(scores))
    if class_index >= len(EMOTION_LABELS):
        return jsonify(error="Emotion model returned an unexpected number of classes."), 500
    top_classes = np.argsort(scores)[::-1][:3]
    alternatives = [
        {"emotion": EMOTION_LABELS[int(index)], "score": float(scores[index])}
        for index in top_classes
    ]
    return jsonify(
        emotion=EMOTION_LABELS[class_index],
        score=float(scores[class_index]),
        alternatives=alternatives,
    )
