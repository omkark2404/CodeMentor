from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO
import auth
import database
import analyzer
import websocket as ws
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    if auth.register(username, password):
        return jsonify({"message": "User registered"}), 201
    return jsonify({"error": "User exists"}), 400

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    token = auth.login(username, password)
    if token:
        return jsonify({"token": token})
    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/analyze', methods=['POST'])
def analyze():
    token = request.headers.get('Authorization')
    if not auth.verify_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    code = data.get('code')
    language = data.get('language')
    if not code or not language:
        return jsonify({"error": "code and language are required"}), 400
    results = analyzer.analyze_code(code, language)
    user_id = auth.get_user_id_from_token(token)
    analysis_id = database.save_analysis(user_id, code, language, results)
    return jsonify({**results, "analysis_id": analysis_id})

@app.route('/api/history', methods=['GET'])
def history():
    token = request.headers.get('Authorization')
    if not auth.verify_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    user_id = auth.get_user_id_from_token(token)
    hist = database.get_history(user_id)
    return jsonify({"history": hist})

@app.route('/api/feedback', methods=['POST'])
def feedback():
    token = request.headers.get('Authorization')
    if not auth.verify_token(token):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json or {}
    analysis_id = data.get('analysis_id')
    feedback_text = data.get('feedback')
    rating = data.get('rating')
    if not analysis_id:
        return jsonify({"error": "analysis_id required"}), 400
    user_id = auth.get_user_id_from_token(token)
    database.save_feedback(user_id, analysis_id, feedback_text, rating)
    return jsonify({"message": "Feedback saved"})

@app.route('/api/metrics', methods=['GET'])
def metrics():
    return jsonify({"precision": 0.85, "recall": 0.78, "f1": 0.81})

@app.route('/health', methods=['GET'])
def health():
    return "OK"

socketio.on_namespace(ws.AnalysisNamespace('/ws/analyze'))

if __name__ == '__main__':
    socketio.run(app, port=5000, debug=True)