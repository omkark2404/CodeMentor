from flask import Flask, request, jsonify, g
from flask_cors import CORS
from flask_socketio import SocketIO
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from marshmallow import Schema, fields, ValidationError
import auth
import database
import analyzer
import websocket as ws
import logging
import time
import os
from datetime import datetime
import traceback

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('codementor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Custom exceptions
class CodeMentorException(Exception):
    def __init__(self, message, status_code=500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

class ValidationException(CodeMentorException):
    def __init__(self, message):
        super().__init__(message, 400)

# Request schemas
class LoginSchema(Schema):
    username = fields.Str(required=True, validate=lambda x: len(x.strip()) >= 3)
    password = fields.Str(required=True, validate=lambda x: len(x) >= 6)

class AnalyzeSchema(Schema):
    code = fields.Str(required=True, validate=lambda x: len(x.strip()) > 0)
    language = fields.Str(required=True, validate=lambda x: x in ['c', 'cpp', 'csharp', 'python', 'java', 'javascript', 'r', 'rust'])

class FeedbackSchema(Schema):
    analysis_id = fields.Int(required=True)
    feedback = fields.Str(allow_none=True)
    rating = fields.Int(validate=lambda x: 1 <= x <= 5, allow_none=True)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = auth.SECRET_KEY  # single source: backend/auth.py

# CORS configuration
ALLOWED_ORIGINS = os.getenv('ALLOWED_ORIGINS', 'http://localhost:5173').split(',')
CORS(app, origins=ALLOWED_ORIGINS)

# Rate limiting
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["1000 per day", "100 per hour"],
    storage_uri=os.getenv('REDIS_URL', 'memory://')
)

# WebSocket
socketio = SocketIO(app, cors_allowed_origins=ALLOWED_ORIGINS)

# Request middleware
@app.before_request
def before_request():
    g.start_time = time.time()
    g.request_id = datetime.now().strftime('%Y%m%d%H%M%S') + str(int(time.time() * 1000) % 1000)
    logger.info(f"Request started - ID: {g.request_id}, Method: {request.method}, Path: {request.path}")

@app.after_request
def after_request(response):
    duration = time.time() - g.start_time
    logger.info(f"Request completed - ID: {g.request_id}, Status: {response.status_code}, Duration: {duration:.3f}s")
    response.headers['X-Request-ID'] = g.request_id
    return response

# Error handlers
@app.errorhandler(ValidationException)
def handle_validation_error(error):
    return jsonify({"error": error.message, "request_id": g.get('request_id')}), error.status_code

@app.errorhandler(CodeMentorException)
def handle_custom_error(error):
    return jsonify({"error": error.message, "request_id": g.get('request_id')}), error.status_code

@app.errorhandler(ValidationError)
def handle_marshmallow_error(error):
    return jsonify({"error": "Validation failed", "details": error.messages, "request_id": g.get('request_id')}), 400

@app.errorhandler(500)
def handle_internal_error(error):
    logger.error(f"Internal server error: {traceback.format_exc()}")
    return jsonify({"error": "Internal server error", "request_id": g.get('request_id')}), 500

# API Routes
@app.route('/api/v1/health', methods=['GET'])
def health():
    try:
        # Check database connection
        db_status = database.check_connection()
        
        # Check model availability
        model_status = analyzer.check_model_status()
        
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "services": {
                "database": "up" if db_status else "down",
                "ml_model": "up" if model_status else "down"
            }
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({"status": "unhealthy", "error": str(e)}), 503

# Additional health/model endpoints
@app.route('/api/model-status', methods=['GET'])
def model_status():
    """Detailed model status for monitoring."""
    try:
        status = analyzer.check_model_status()
        return jsonify(status)
    except Exception as e:
        logger.error(f"Model status failed: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/health', methods=['GET'])
def simple_health():
    """Simple overall health including model."""
    try:
        model_info = analyzer.check_model_status()
        return jsonify({
            "status": "OK",
            "timestamp": datetime.utcnow().isoformat(),
            "model": model_info
        })
    except Exception as e:
        logger.error(f"Simple health failed: {e}")
        return jsonify({"status": "unhealthy", "error": str(e)}), 503

@app.route('/api/v1/register', methods=['POST'])
@limiter.limit("5 per minute")
def register():
    try:
        schema = LoginSchema()
        data = schema.load(request.json or {})
        
        if auth.register(data['username'], data['password']):
            logger.info(f"User registered successfully: {data['username']}")
            return jsonify({"message": "User registered successfully"}), 201
        else:
            raise ValidationException("Username already exists")
            
    except ValidationError as e:
        raise ValidationException(f"Invalid input: {e.messages}")
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise CodeMentorException("Registration failed")

@app.route('/api/v1/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    try:
        schema = LoginSchema()
        data = schema.load(request.json or {})
        
        token = auth.login(data['username'], data['password'])
        if token:
            logger.info(f"User logged in successfully: {data['username']}")
            return jsonify({"token": token, "expires_in": 86400})
        else:
            raise ValidationException("Invalid credentials")
            
    except ValidationError as e:
        raise ValidationException(f"Invalid input: {e.messages}")
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise CodeMentorException("Login failed")

@app.route('/api/v1/analyze', methods=['POST'])
@limiter.limit("20 per minute")
def analyze():
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not auth.verify_token(token):
            raise CodeMentorException("Unauthorized", 401)
        
        schema = AnalyzeSchema()
        data = schema.load(request.json or {})
        
        results = analyzer.analyze_code(data['code'], data['language'])
        user_id = auth.get_user_id_from_token(token)
        analysis_id = database.save_analysis(user_id, data['code'], data['language'], results)
        
        logger.info(f"Code analysis completed for user {user_id}")
        return jsonify({**results, "analysis_id": analysis_id})
        
    except ValidationError as e:
        raise ValidationException(f"Invalid input: {e.messages}")
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise CodeMentorException("Analysis failed")

@app.route('/api/v1/history', methods=['GET'])
@limiter.limit("50 per hour")
def history():
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not auth.verify_token(token):
            raise CodeMentorException("Unauthorized", 401)
        
        user_id = auth.get_user_id_from_token(token)
        page = request.args.get('page', 1, type=int)
        limit = min(request.args.get('limit', 10, type=int), 50)
        
        history_data = database.get_history_paginated(user_id, page, limit)
        return jsonify(history_data)
        
    except Exception as e:
        logger.error(f"History retrieval error: {e}")
        raise CodeMentorException("Failed to retrieve history")

@app.route('/api/v1/feedback', methods=['POST'])
@limiter.limit("10 per hour")
def feedback():
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not auth.verify_token(token):
            raise CodeMentorException("Unauthorized", 401)
        
        schema = FeedbackSchema()
        data = schema.load(request.json or {})
        
        user_id = auth.get_user_id_from_token(token)
        database.save_feedback(user_id, data['analysis_id'], data.get('feedback'), data.get('rating'))
        
        logger.info(f"Feedback saved for analysis {data['analysis_id']}")
        return jsonify({"message": "Feedback saved successfully"})
        
    except ValidationError as e:
        raise ValidationException(f"Invalid input: {e.messages}")
    except Exception as e:
        logger.error(f"Feedback error: {e}")
        raise CodeMentorException("Failed to save feedback")

@app.route('/api/v1/metrics', methods=['GET'])
def metrics():
    try:
        metrics_data = analyzer.get_model_metrics()
        return jsonify(metrics_data)
    except Exception as e:
        logger.error(f"Metrics error: {e}")
        raise CodeMentorException("Failed to retrieve metrics")

# WebSocket namespace
socketio.on_namespace(ws.AnalysisNamespace('/ws/analyze'))

if __name__ == '__main__':
    socketio.run(app, port=5000, debug=os.getenv('DEBUG', 'False').lower() == 'true')