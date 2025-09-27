# 🧠 Mood Journal AI

A full-stack AI-powered mood journaling application that analyzes user input to predict sentiment and emotion using machine learning.

---

## 📁 Project Structure

```
MOOD_JOURNAL_AI/
├── backend/              # Flask backend with Keras models
│   ├── api/
│   │   ├── app.py
│   │   ├── sentiment_api.py
│   │   ├── emotion_api.py
│   │   └── utils.py
│   ├── models/
│   │   ├── sentiment_model.h5
│   │   ├── emotion_model.h5
│   │   └── tokenizer.pkl
│   └── requirements.txt
│
├── flutter_app/          # Flutter frontend mobile app
│   ├── lib/
│   │   ├── main.dart
│   │   ├── screens/
│   │   └── services/
│   └── pubspec.yaml
│
├── README.md             # Project overview and setup
├── .gitignore            # Files to ignore in git
```

---

## 🚀 Features

- Input text and receive AI-predicted sentiment and emotion
- Uses pre-trained Keras models
- Full Flutter mobile UI with navigation and result display
- Modular backend APIs using Flask Blueprints

---

## ⚙️ Setup Guide

### 1. Backend (Flask)

#### Requirements
- Python 3.8+
- pip

#### Steps
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd api
python app.py
```
> Runs on `http://127.0.0.1:5000`

---

### 2. Frontend (Flutter)

#### Requirements
- Flutter SDK
- Android/iOS emulator or physical device

#### Steps
```bash
cd flutter_app
flutter pub get
flutter run
```

> 📌 If using Android emulator, set API URL to `http://10.0.2.2:5000`

---

## 🌐 API Endpoints

| Route | Method | Description |
|-------|--------|-------------|
| `/sentiment/predict` | POST | Predict sentiment from text |
| `/emotion/predict`   | POST | Predict emotion from text   |

#### Request:
```json
{ "text": "I'm feeling amazing!" }
```
#### Response:
```json
{ "sentiment": "Positive", "emotion": "Happy" }
```

---

## 📦 Model Info

- Models trained using Keras on labeled emotion/sentiment datasets
- Tokenizer (`tokenizer.pkl`) is used for input text preprocessing

---

## 🛠 Future Work

- Real-time camera-based emotion detection
- Mood tracking history and analytics
- Dark/light theme toggle

---

## 📄 License

MIT License