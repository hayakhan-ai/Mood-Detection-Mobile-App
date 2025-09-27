import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential 
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout
from tensorflow.keras.preprocessing.text import Tokenizer 
from tensorflow.keras.preprocessing.sequence import pad_sequences 
import os
import pickle  # For saving tokenizer

# Paths
data_path = "backend/dataset/sentiment140/training.1600000.processed.noemoticon.csv"
model_path = "backend/models/sentiment_model.h5"
tokenizer_path = "backend/models/tokenizer.pkl"

# Load dataset
df = pd.read_csv(data_path, encoding="latin1", header=None)
df.columns = ["target", "id", "date", "flag", "user", "text"]

# Binary classification (0 = negative, 1 = positive)
df["target"] = df["target"].apply(lambda x: 1 if x == 4 else 0)

# Tokenization
tokenizer = Tokenizer(num_words=5000, oov_token="<OOV>")
tokenizer.fit_on_texts(df["text"])
sequences = tokenizer.texts_to_sequences(df["text"])
padded = pad_sequences(sequences, maxlen=50, truncating='post')

# Split
X = padded
y = df["target"].values

# Model architecture
model = Sequential([
    Embedding(input_dim=5000, output_dim=64, input_length=50),
    LSTM(64, return_sequences=False),
    Dropout(0.5),
    Dense(1, activation='sigmoid')
])

model.compile(loss="binary_crossentropy", optimizer="adam", metrics=["accuracy"])

# Train model
model.fit(X, y, batch_size=64, epochs=5, validation_split=0.2)

# Save model
os.makedirs("backend/models", exist_ok=True)
model.save(model_path)

# Save tokenizer
with open(tokenizer_path, "wb") as f:
    pickle.dump(tokenizer, f)

print(f"✅ Sentiment model saved to {model_path}")
print(f"✅ Tokenizer saved to {tokenizer_path}")
