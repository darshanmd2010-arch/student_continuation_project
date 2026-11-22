import os
import sys
import logging
from pathlib import Path
from flask import Flask, render_template

# Ensure base directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import Config
from database.db_connection import init_db
from models.database_models import AdminModel, DatasetSeparationModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory for the Flask Higher Education System."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Register Blueprints
    from routes.home import home_bp
    from routes.student import student_bp
    from routes.admin import admin_bp
    from routes.prediction import prediction_bp
    from routes.analytics import analytics_bp
    from routes.counselling import counselling_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(counselling_bp)

    # Global Context Processors
    @app.context_processor
    def inject_global_data():
        return {
            'app_title': 'AI-Based Higher Education Advisory System',
            'current_year': 2026
        }

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error(f"Internal server error: {e}")
        return render_template('500.html'), 500

    # Ensure required directories exist
    Config.DATASET_DIR.mkdir(parents=True, exist_ok=True)
    Config.SAVED_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    Config.EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    Config.STATIC_IMG_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize Database and Ensure Default Admin on Startup
    try:
        init_db()
        AdminModel.ensure_default_admin()
        logger.info("Application initialized with database and admin checks completed.")
    except Exception as e:
        logger.warning(f"Database initialization warning on startup (will retry on request): {e}")

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("=" * 70)
    print("  AI-Based Higher Education Continuation Prediction & Student Counselling")
    print(f"  Running on: http://localhost:{port}")
    print("  Admin Credentials: username: admin | password: admin123")
    print("=" * 70)
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG)
