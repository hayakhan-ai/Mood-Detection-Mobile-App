from flask import Flask
from flask_cors import CORS 
from sentiment_api import sentiment_bp
from emotion_api import emotion_model_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(sentiment_bp, url_prefix='/sentiment')
app.register_blueprint(emotion_model_bp, url_prefix='/emotion')

if __name__ == '__main__':
    app.run(debug=True)

