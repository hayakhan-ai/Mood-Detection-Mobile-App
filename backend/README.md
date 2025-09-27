# 🧠 Backend – Mood Journal AI

This is the Flask backend for the Mood Journal AI project. It serves two Keras-based models for sentiment and emotion detection from user input text.

---

## 📂 Structure

```
backend/
├── api/
│   ├── app.py
│   ├── sentiment_api.py
│   ├── emotion_api.py
│   └── utils.py
├── models/
│   ├── sentiment_model.h5
│   ├── emotion_model.h5
│   └── tokenizer.pkl
└── requirements.txt
```

---

## 🚀 Endpoints

| Route | Method | Description |
|-------|--------|-------------|
| `/sentiment/predict` | POST | Predict sentiment from text |
| `/emotion/predict`   | POST | Predict emotion from text   |

---

## 🔧 Setup

### 1. Install Python
Use Python 3.8+

### 2. Create a Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Flask App
```bash
cd api
python app.py
```

Server will run at: `http://127.0.0.1:5000`

---

## 🔁 Input Example

Request (JSON):
```json
{ "text": "I feel awesome!" }
```

Response:
```json
{ "emotion": "Happy", "sentiment": "Positive" }
```

---

## 🧠 Model Info

- Keras models trained separately and saved in `models/`
- Text is tokenized using `tokenizer.pkl` and padded

---

## 🛡️ Notes

- Ensure CORS is enabled for frontend to communicate
- Tokenizer and preprocessing handled in `utils.py`

---

## 📄 License

MIT