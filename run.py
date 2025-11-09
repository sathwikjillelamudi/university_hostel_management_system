# run.py
from flask import Flask, redirect, url_for, session, request, jsonify
import logging
from backend.config import config
from backend.database.db import db
from backend.routes.auth import auth_bp
from backend.routes.admin import admin_bp
from backend.routes.student import student_bp

app = Flask(__name__,
            template_folder=config['development'].TEMPLATE_FOLDER,
            static_folder=config['development'].STATIC_FOLDER)
app.config.from_object(config['development'])

# Set up logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(student_bp)

@app.route('/')
def index():
    """Root route - redirect to appropriate dashboard or login"""
    if 'user_id' in session:
        if session.get('user_type') == 'Admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))
    return redirect(url_for('auth.login'))

@app.route('/welcome', methods=['GET'])
def welcome():
    """Welcome endpoint that logs requests and returns a JSON response"""
    logger.info(f"Request received: {request.method} {request.path}")
    return jsonify({'message': 'Welcome to the Flask API Service!'})

if __name__ == '__main__':
    app.run(debug=True)
