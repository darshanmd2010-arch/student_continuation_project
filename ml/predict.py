import os
import sys
import json
import logging
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

# Ensure project root is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ml.preprocess import FEATURE_COLUMNS
from ml.feature_importance import explain_single_prediction
from database.db_connection import execute_query

logger = logging.getLogger(__name__)

class HistoricalModelPredictor:
    _instance = None
    _artifacts = None

    @classmethod
    def get_artifacts(cls):
        """Lazy loader for persisted ML model pipeline."""
        if cls._artifacts is None:
            model_path = BASE_DIR / 'saved_models' / 'student_model.joblib'
            if not model_path.exists():
                raise FileNotFoundError(
                    f"Model file not found at {model_path}. Please execute 'python -m ml.train_model' first."
                )
            cls._artifacts = joblib.load(model_path)
            logger.info(f"Loaded trained ML model: {cls._artifacts.get('model_name')}")
        return cls._artifacts

    @classmethod
    def predict(cls, input_data: dict, student_ref: str = None, log_to_db: bool = True):
        """
        Executes prediction on the 27 historical student attributes.
        Returns:
            - predicted_outcome ('Graduate', 'Dropout', 'Enrolled')
            - confidence_score (float, 0-100%)
            - probabilities (dict of % per outcome)
            - risk_level ('Low Risk', 'Moderate Risk', 'High Risk')
            - contributing_factors (list of explanations)
        """
        artifacts = cls.get_artifacts()
        pipe = artifacts['pipeline']
        class_names = artifacts['class_names']
        feature_columns = artifacts['feature_columns']
        top_features = artifacts.get('top_features', [])

        # Build single-row DataFrame with identical feature ordering
        row_dict = {}
        for col in feature_columns:
            val = input_data.get(col)
            if val is None:
                # Default fallback values for missing inputs
                val = 0.0 if 'rate' in col or 'grade' in col or 'GDP' in col else 0
            row_dict[col] = [val]

        df_input = pd.DataFrame(row_dict)[feature_columns]

        # Predict outcome and class probabilities
        predicted_outcome = pipe.predict(df_input)[0]
        
        probabilities = {}
        if hasattr(pipe, 'predict_proba'):
            probs = pipe.predict_proba(df_input)[0]
            for cname, pval in zip(class_names, probs):
                probabilities[cname] = round(float(pval) * 100, 2)
            confidence_score = round(float(np.max(probs)) * 100, 2)
        else:
            confidence_score = 80.0
            probabilities = {predicted_outcome: 100.0}

        prob_dropout = probabilities.get('Dropout', 0.0)
        prob_graduate = probabilities.get('Graduate', 0.0)
        prob_enrolled = probabilities.get('Enrolled', 0.0)

        # Risk Classification
        if predicted_outcome == 'Dropout' or prob_dropout >= 45.0:
            risk_level = 'High Risk'
            risk_badge = 'danger'
        elif predicted_outcome == 'Enrolled' or prob_dropout >= 25.0:
            risk_level = 'Moderate Risk'
            risk_badge = 'warning'
        else:
            risk_level = 'Low Risk'
            risk_badge = 'success'

        # Feature explanation
        contributing_factors = explain_single_prediction(input_data, top_features)

        result = {
            'student_ref': student_ref or 'Anonymous Evaluation',
            'predicted_outcome': predicted_outcome,
            'confidence_score': confidence_score,
            'probabilities': probabilities,
            'prob_graduate': prob_graduate,
            'prob_dropout': prob_dropout,
            'prob_enrolled': prob_enrolled,
            'risk_level': risk_level,
            'risk_badge': risk_badge,
            'model_name': artifacts.get('model_name', 'Random Forest'),
            'contributing_factors': contributing_factors,
            'disclaimer': (
                "Educational Insight Disclaimer: This prediction is an algorithmic statistical estimate based on "
                "historical university patterns and does not constitute a guaranteed future outcome. Timely intervention, "
                "mentoring, and financial support can significantly reverse non-continuation or dropout risks."
            )
        }

        # Optionally log prediction to MySQL
        if log_to_db:
            try:
                execute_query(
                    """
                    INSERT INTO ml_predictions (
                        student_ref, predicted_outcome, confidence_score,
                        prob_graduate, prob_dropout, prob_enrolled, risk_level,
                        top_factors_json, input_features_json
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        result['student_ref'],
                        predicted_outcome,
                        confidence_score,
                        prob_graduate,
                        prob_dropout,
                        prob_enrolled,
                        risk_level,
                        json.dumps(contributing_factors),
                        json.dumps(input_data)
                    )
                )
            except Exception as e:
                logger.error(f"Failed to log prediction to database: {e}")

        return result
