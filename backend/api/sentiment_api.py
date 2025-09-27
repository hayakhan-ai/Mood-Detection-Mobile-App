# sentiment_api.py

from flask import Blueprint, request, jsonify
import tensorflow as tf
import pickle
import numpy as np

sentiment_bp = Blueprint('sentiment', __name__)

# Load model and tokenizer
model = tf.keras.models.load_model('backend/models/sentiment_model.h5')

with open('backend/models/tokenizer.pkl', 'rb') as f:
    tokenizer = pickle.load(f)

@sentiment_bp.route('/predict', methods=['POST'])
def predict_sentiment():
    data = request.get_json()
    text = data.get('text', '')

    # Preprocess text
    sequences = tokenizer.texts_to_sequences([text])
    padded = tf.keras.preprocessing.sequence.pad_sequences(sequences, maxlen=100)

    # Predict
    prediction = model.predict(padded)[0]
    sentiment = np.argmax(prediction)

    return jsonify({'sentiment': int(sentiment)})
