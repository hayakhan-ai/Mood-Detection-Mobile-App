from flask import Blueprint, request, jsonify
import numpy as np
from tensorflow.keras.models import load_model 
import pickle
from utils import preprocess_text

emotion_model_bp = Blueprint('emotion_model_bp', __name__)

# Load the model and tokenizer
model = load_model('backend/models/emotion_model.h5')

with open('backend/models/tokenizer.pkl', 'rb') as f:
    tokenizer = pickle.load(f)

@emotion_model_bp.route('/predict', methods=['POST'])
def predict_emotion():
    data = request.get_json()
    if 'text' not in data:
        return jsonify({'error': 'No input text provided'}), 400

    text = data['text']
    input_data = preprocess_text(text, tokenizer)

    prediction = model.predict(input_data)
    predicted_class = int(np.argmax(prediction))

    return jsonify({'emotion': predicted_class})
