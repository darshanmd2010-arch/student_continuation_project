import logging
from flask import Blueprint, render_template, jsonify, request
from modules.data_analysis import get_survey_analysis, get_chart_data

logger = logging.getLogger(__name__)
analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('')
def analytics_view():
    """Comprehensive Data Analysis and Visualizations Dashboard."""
    analysis = get_survey_analysis()
    return render_template('analytics.html', analysis=analysis)

@analytics_bp.route('/api/charts')
def charts_api():
    """API endpoint providing real-time Chart.js datasets from MySQL."""
    try:
        charts = get_chart_data()
        return jsonify(charts)
    except Exception as e:
        logger.error(f"Error serving chart data: {e}")
        return jsonify({'error': str(e)}), 500
