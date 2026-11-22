import json
import joblib
import logging
import pandas as pd
import numpy as np
from config import Config
from database.db_connection import execute_query, fetch_all, fetch_one
from models.train_model import NUMERIC_FEATURES, CATEGORICAL_FEATURES

logger = logging.getLogger(__name__)

_model_pipeline = None

def get_model():
    """Load and cache the trained ML pipeline."""
    global _model_pipeline
    if _model_pipeline is None:
        if not Config.MODEL_PATH.exists():
            from models.train_model import train_and_evaluate_models
            train_and_evaluate_models()
        _model_pipeline = joblib.load(Config.MODEL_PATH)
    return _model_pipeline

def get_metrics():
    """Load model evaluation metrics."""
    if Config.METRICS_PATH.exists():
        with open(Config.METRICS_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def predict_student(student_data):
    """
    Predict continuation status and probabilities for a single student.
    student_data: dict containing student attributes.
    Returns: dict with prediction, probability, risk level, and confidence.
    """
    pipeline = get_model()
    
    # Prepare row DataFrame
    row = {}
    for col in NUMERIC_FEATURES:
        val = student_data.get(col)
        try:
            row[col] = float(val) if val is not None and str(val).strip() != '' else 0.0
        except (ValueError, TypeError):
            row[col] = 0.0

    for col in CATEGORICAL_FEATURES:
        val = student_data.get(col)
        row[col] = str(val).strip() if val is not None and str(val).strip() != '' else 'Unknown'

    df_row = pd.DataFrame([row])[NUMERIC_FEATURES + CATEGORICAL_FEATURES]

    # Predict
    pred_class = pipeline.predict(df_row)[0]
    
    prob_continue = 50.0
    prob_discontinue = 50.0
    if hasattr(pipeline, 'predict_proba'):
        probas = pipeline.predict_proba(df_row)[0]
        # Classes: 0 = No (Not Continue), 1 = Yes (Continue)
        classes = list(pipeline.classes_)
        if 1 in classes:
            idx_1 = classes.index(1)
            prob_continue = round(float(probas[idx_1]) * 100, 2)
            prob_discontinue = round(100.0 - prob_continue, 2)
        else:
            prob_continue = 50.0
            prob_discontinue = 50.0

    # Risk level determination
    if prob_continue >= 65.0:
        risk_level = 'Low'
    elif prob_continue >= 45.0:
        risk_level = 'Medium'
    else:
        risk_level = 'High'

    result = {
        'prediction': 'Continue' if pred_class == 1 else 'Not Continue',
        'prediction_code': 'Yes' if pred_class == 1 else 'No',
        'probability_continue': prob_continue,
        'probability_discontinue': prob_discontinue,
        'confidence': max(prob_continue, prob_discontinue),
        'risk_level': risk_level
    }
    return result

def save_prediction(student_id, prediction_result, model_name=None):
    """Save prediction result to MySQL ml_model_results table."""
    if not model_name:
        metrics = get_metrics()
        model_name = metrics.get('best_model', 'Logistic Regression') if metrics else 'Classification Model'

    sql = """
        INSERT INTO ml_model_results 
        (student_id, predicted_continuation, prediction_probability, model_name, model_version, prediction_timestamp)
        VALUES (%s, %s, %s, %s, '1.0', NOW())
    """
    params = (
        student_id,
        prediction_result['prediction_code'],
        prediction_result['probability_continue'],
        model_name
    )
    return execute_query(sql, params)

def get_student_prediction(student_id):
    """Get the latest saved prediction for a student from database."""
    sql = """
        SELECT * FROM ml_model_results 
        WHERE student_id = %s 
        ORDER BY prediction_timestamp DESC 
        LIMIT 1;
    """
    return fetch_one(sql, (student_id,))

def batch_predict_all(limit=1000):
    """Run predictions for students in database who don't have predictions yet."""
    sql = """
        SELECT s.* FROM students s
        LEFT JOIN ml_model_results r ON s.Student_ID = r.student_id
        WHERE r.id IS NULL
        LIMIT %s;
    """
    students = fetch_all(sql, (limit,))
    if not students:
        return 0

    count = 0
    metrics = get_metrics()
    model_name = metrics.get('best_model', 'Classification Model') if metrics else 'ML Model'

    for st in students:
        pred = predict_student(st)
        save_prediction(st['Student_ID'], pred, model_name)
        count += 1

    return count
