import json
import logging
from flask import Blueprint, render_template, request, jsonify, flash
from ml.predict import HistoricalModelPredictor
from config import Config

logger = logging.getLogger(__name__)
prediction_bp = Blueprint('prediction', __name__, url_prefix='/prediction')

# Presets for instant interactive testing of different outcomes
SAMPLE_PRESETS = {
    "high_achiever": {
        "name": "High Achieving Student (Probable Graduate)",
        "data": {
            "Marital status": 1,
            "Application mode": 1,
            "Application order": 1,
            "Course": 9500,
            "Daytime/evening attendance": 1,
            "Previous qualification": 1,
            "Nationality": 1,
            "Mother's qualification": 1,
            "Father's qualification": 1,
            "Mother's occupation": 3,
            "Father's occupation": 3,
            "Displaced": 1,
            "Educational special needs": 0,
            "Debtor": 0,
            "Tuition fees up to date": 1,
            "Gender": 0,
            "Scholarship holder": 1,
            "Age at enrollment": 19,
            "International": 0,
            "Curricular units credited": 0,
            "Curricular units enrolled": 12,
            "Curricular units evaluations": 14,
            "Curricular units approved": 12,
            "Curricular units grade": 15.8,
            "Unemployment rate": 10.8,
            "Inflation rate": 1.4,
            "GDP": 1.74
        }
    },
    "at_risk_dropout": {
        "name": "High Risk Student (Probable Dropout)",
        "data": {
            "Marital status": 1,
            "Application mode": 17,
            "Application order": 2,
            "Course": 9147,
            "Daytime/evening attendance": 0,
            "Previous qualification": 1,
            "Nationality": 1,
            "Mother's qualification": 19,
            "Father's qualification": 19,
            "Mother's occupation": 9,
            "Father's occupation": 9,
            "Displaced": 0,
            "Educational special needs": 0,
            "Debtor": 1,
            "Tuition fees up to date": 0,
            "Gender": 1,
            "Scholarship holder": 0,
            "Age at enrollment": 34,
            "International": 0,
            "Curricular units credited": 0,
            "Curricular units enrolled": 10,
            "Curricular units evaluations": 4,
            "Curricular units approved": 1,
            "Curricular units grade": 9.2,
            "Unemployment rate": 13.9,
            "Inflation rate": -0.3,
            "GDP": -1.7
        }
    },
    "enrolled_borderline": {
        "name": "Borderline Enrolled Student",
        "data": {
            "Marital status": 1,
            "Application mode": 8,
            "Application order": 1,
            "Course": 9238,
            "Daytime/evening attendance": 1,
            "Previous qualification": 1,
            "Nationality": 1,
            "Mother's qualification": 3,
            "Father's qualification": 3,
            "Mother's occupation": 5,
            "Father's occupation": 7,
            "Displaced": 1,
            "Educational special needs": 0,
            "Debtor": 0,
            "Tuition fees up to date": 1,
            "Gender": 0,
            "Scholarship holder": 0,
            "Age at enrollment": 22,
            "International": 0,
            "Curricular units credited": 0,
            "Curricular units enrolled": 12,
            "Curricular units evaluations": 10,
            "Curricular units approved": 7,
            "Curricular units grade": 11.5,
            "Unemployment rate": 12.4,
            "Inflation rate": 0.5,
            "GDP": 0.79
        }
    }
}

@prediction_bp.route('', methods=['GET', 'POST'])
def prediction_view():
    """Machine learning prediction interface for historical student dropout/graduate outcomes."""
    prediction_result = None
    input_values = SAMPLE_PRESETS['high_achiever']['data'].copy()
    student_ref = "Sample Evaluation Student"

    # Load persisted metrics if available
    metrics_data = {}
    if Config.METRICS_PATH.exists():
        with open(Config.METRICS_PATH, 'r', encoding='utf-8') as f:
            metrics_data = json.load(f)

    if request.method == 'POST':
        try:
            student_ref = request.form.get('student_ref', 'Evaluated Student').strip()
            
            # Extract the 27 input features from the form
            form_data = {}
            int_fields = [
                'Marital status', 'Application mode', 'Application order', 'Course',
                'Daytime/evening attendance', 'Previous qualification', 'Nationality',
                "Mother's qualification", "Father's qualification", "Mother's occupation",
                "Father's occupation", 'Displaced', 'Educational special needs', 'Debtor',
                'Tuition fees up to date', 'Gender', 'Scholarship holder', 'Age at enrollment',
                'International', 'Curricular units credited', 'Curricular units enrolled',
                'Curricular units evaluations', 'Curricular units approved'
            ]
            float_fields = [
                'Curricular units grade', 'Unemployment rate', 'Inflation rate', 'GDP'
            ]

            for field in int_fields:
                form_data[field] = int(request.form.get(field, input_values.get(field, 0)))

            for field in float_fields:
                form_data[field] = float(request.form.get(field, input_values.get(field, 0.0)))

            input_values = form_data
            prediction_result = HistoricalModelPredictor.predict(
                input_data=form_data,
                student_ref=student_ref,
                log_to_db=True
            )
            flash("Prediction executed successfully using trained Machine Learning Pipeline!", "success")

        except Exception as e:
            logger.error(f"Error during ML prediction: {e}")
            flash(f"Prediction error: {str(e)}", "danger")

    # Create normalized input map for robust template binding without quote escaping issues
    norm_inputs = {
        col.replace("'", "").replace("/", "_").replace(" ", "_"): v
        for col, v in input_values.items()
    }

    return render_template(
        'prediction.html',
        prediction_result=prediction_result,
        input_values=input_values,
        norm_inputs=norm_inputs,
        student_ref=student_ref,
        metrics=metrics_data,
        presets=SAMPLE_PRESETS
    )

@prediction_bp.route('/api/preset/<preset_key>')
def get_preset_api(preset_key):
    """API endpoint to fetch JSON preset values for interactive auto-fill."""
    if preset_key in SAMPLE_PRESETS:
        return jsonify(SAMPLE_PRESETS[preset_key])
    return jsonify({'error': 'Preset not found'}), 404
