from flask import Flask
from flask_pymongo import PyMongo
from flask_login import LoginManager
import logging
from logging.handlers import RotatingFileHandler
import os

mongo = PyMongo()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.secret_key = "supersecretkey"
    app.config["MONGO_URI"] = "mongodb://localhost:27017/student_mgmt"
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0  # Disable caching in development

    # Setup logging - console only in debug mode to avoid file permission issues
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    # Disable file logging completely to avoid Windows permission errors
    # Logs will show in console when running in debug mode
    app.logger.setLevel(logging.INFO)
    
    # Only log startup if not in reloader process
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        app.logger.info('Student Management System startup')

    mongo.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    
    # Disable template caching in development
    @app.after_request
    def add_header(response):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        app.logger.error(f'404 error: {error}')
        return "Page not found", 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'500 error: {error}')
        return "Internal server error", 500

    # Blueprints
    try:
        from .controllers.auth_controller import auth_bp
        from .controllers.admin_controller import admin_bp
        from .controllers.teacher_controller import teacher_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(admin_bp, url_prefix="/admin")
        app.register_blueprint(teacher_bp, url_prefix="/teacher")
        
        app.logger.info('All blueprints registered successfully')
    except Exception as e:
        app.logger.error(f'Error registering blueprints: {e}')
        raise

    return app

