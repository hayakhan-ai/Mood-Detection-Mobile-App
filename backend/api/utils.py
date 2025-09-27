# backend/api/utils.py

import pickle
import numpy as np
from tensorflow.keras.preprocessing.sequence import pad_sequences # pyright: ignore[reportMissingImports]

def load_tokenizer(path):
    with open(path, 'rb') as f:
        return pickle.load(f)

def preprocess_text(text, tokenizer, max_len=100):
    sequence = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(sequence, maxlen=max_len)
    return padded
