import sys
import json
import logging
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ml.preprocess import NUMERIC_FEATURES, CATEGORICAL_FEATURES
from ml.feature_importance import explain_single_prediction
from database.db_connection import execute_query

logger = logging.getLogger(__name__)


class HistoricalModelPredictor:
    _instance = None
    _artifacts = None

    @classmethod
    def get_artifacts(cls, force_reload: bool = False):
        """Lazy loader for persisted ML model pipeline."""
        if cls._artifacts is None or force_reload:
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
        Executes prediction on the 16 Indian Higher Education Continuation attributes.
        Returns:
            - predicted_outcome ('Continue', 'Not Continuing', 'Undecided')
            - confidence_score (float, 0-100%)
            - probabilities (dict of % per outcome)
            - prob_continue, prob_not_continuing, prob_undecided
            - risk_level ('Low Risk', 'Moderate Risk', 'High Risk')
            - contributing_factors (list of explanations)
        """
        artifacts = cls.get_artifacts()
        pipe = artifacts['pipeline']
        class_names = artifacts['class_names']
        feature_columns = artifacts['feature_columns']
        top_features = artifacts.get('top_features', [])

        numeric_defaults = {
            'Age': 21,
            'Cumulative_GPA': 7.0,
            'Attendance_Percentage': 75.0,
            'Backlogs_Count': 0,
            'Family_Income_LPA': 4.0,
            'Entrance_Exam_Readiness': 55.0
        }
        categorical_defaults = {
            'Gender': 'Male',
            'Current_Qualification': 'BCA',
            'College_Type': 'Private',
            'Scholarship_Eligible': 'No',
            'Financial_Difficulty': 'Moderate',
            'Need_To_Work_For_Family': 'No',
            'Family_Support': 'Medium',
            'Career_Clarity': 'Exploring',
            'Mentoring_Received': 'No',
            'Preferred_Study_Mode': 'Regular'
        }

        row_dict = {}
        cleaned_input = {}
        for col in feature_columns:
            val = input_data.get(col)
            if col in NUMERIC_FEATURES:
                try:
                    parsed = float(val) if val is not None and str(val).strip() != '' else numeric_defaults.get(col, 0.0)
                    if col in ('Age', 'Backlogs_Count'):
                        parsed = int(round(parsed))
                except (ValueError, TypeError):
                    parsed = numeric_defaults.get(col, 0.0)
                row_dict[col] = [parsed]
                cleaned_input[col] = parsed
            else:
                parsed = str(val).strip() if val is not None and str(val).strip() != '' else categorical_defaults.get(col, 'Unknown')
                row_dict[col] = [parsed]
                cleaned_input[col] = parsed

        df_input = pd.DataFrame(row_dict)[feature_columns]

        predicted_outcome = str(pipe.predict(df_input)[0])

        probabilities = {}
        if hasattr(pipe, 'predict_proba'):
            probs = pipe.predict_proba(df_input)[0]
            pipeline_classes = list(pipe.classes_) if hasattr(pipe, 'classes_') else class_names
            for cname, pval in zip(pipeline_classes, probs):
                probabilities[str(cname)] = round(float(pval) * 100, 2)
            confidence_score = round(float(np.max(probs)) * 100, 2)
        else:
            confidence_score = 85.0
            probabilities = {predicted_outcome: 100.0}

        prob_continue = probabilities.get('Continue', 0.0)
        prob_not_continuing = probabilities.get('Not Continuing', 0.0)
        prob_undecided = probabilities.get('Undecided', 0.0)

        if predicted_outcome == 'Not Continuing' or prob_not_continuing >= 45.0:
            risk_level = 'High Risk'
            risk_badge = 'danger'
        elif predicted_outcome == 'Undecided' or prob_not_continuing >= 25.0:
            risk_level = 'Moderate Risk'
            risk_badge = 'warning'
        else:
            risk_level = 'Low Risk'
            risk_badge = 'success'

        contributing_factors = explain_single_prediction(cleaned_input, top_features)

        result = {
            'student_ref': student_ref or 'Anonymous Evaluation',
            'predicted_outcome': predicted_outcome,
            'confidence_score': confidence_score,
            'probabilities': probabilities,
            'prob_continue': prob_continue,
            'prob_not_continuing': prob_not_continuing,
            'prob_undecided': prob_undecided,
            'risk_level': risk_level,
            'risk_badge': risk_badge,
            'model_name': artifacts.get('model_name', 'Logistic Regression'),
            'contributing_factors': contributing_factors,
            'disclaimer': (
                "Educational Insight Disclaimer: This prediction is an algorithmic statistical estimate based on "
                "academic, financial, and family support patterns and does not constitute a guaranteed future outcome. "
                "Timely mentoring, scholarships, and flexible study options can significantly improve continuation."
            )
        }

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
                        prob_continue,
                        prob_not_continuing,
                        prob_undecided,
                        risk_level,
                        json.dumps(contributing_factors),
                        json.dumps(cleaned_input)
                    )
                )
            except Exception as e:
                logger.error(f"Failed to log prediction to database: {e}")

        return result


ContinuationModelPredictor = HistoricalModelPredictor
