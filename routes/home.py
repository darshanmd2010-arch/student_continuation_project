from flask import Blueprint, render_template
from models.database_models import StudentModel

home_bp = Blueprint('home', __name__)

@home_bp.route('/')
def index():
    """Render project landing page."""
    summary = StudentModel.get_dashboard_summary()
    return render_template('index.html', summary=summary)
