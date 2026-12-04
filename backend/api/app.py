from pathlib import Path
import sys

from flask import Flask
from flask_cors import CORS

# Make both `python backend/api/app.py` from the repository root and
# `python -m api.app` from the backend directory resolve the API package.
BACKEND_DIR = str(Path(__file__).resolve().parents[1])
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from api.emotion_api import emotion_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(emotion_bp, url_prefix="/emotion")


if __name__ == "__main__":
    # Bind to all interfaces so a physical phone on the same network can connect.
    app.run(host="0.0.0.0", port=5000, debug=False)

