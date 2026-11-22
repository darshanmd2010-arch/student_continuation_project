import numpy as np
import pandas as pd
from ml.preprocess import FEATURE_COLUMNS, NUMERIC_FEATURES, CATEGORICAL_FEATURES

def get_top_features(model, n_top=10):
    """
    Extracts top important features from tree-based or linear models.
    """
    transformed_feature_names = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    
    # Check if model has feature_importances_
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1]
        
        top_features = []
        for idx in indices[:n_top]:
            top_features.append({
                'feature': transformed_feature_names[idx],
                'importance': round(float(importances[idx]), 4)
            })
        return top_features
        
    elif hasattr(model, 'coef_'):
        # For multi-class Logistic Regression, average absolute coefficients
        coef_mean = np.mean(np.abs(model.coef_), axis=0)
        indices = np.argsort(coef_mean)[::-1]
        
        top_features = []
        for idx in indices[:n_top]:
            top_features.append({
                'feature': transformed_feature_names[idx],
                'importance': round(float(coef_mean[idx]), 4)
            })
        return top_features
        
    return []

def explain_single_prediction(input_dict, top_model_features):
    """
    Provides explainable factor contributions for a specific prediction
    by combining model importance with the student's actual values.
    """
    factors = []
    
    # Critical risk rule checks
    if input_dict.get('Tuition fees up to date') == 0:
        factors.append({
            'factor': 'Tuition fees not up to date',
            'impact': 'High Risk of Dropout',
            'category': 'Financial'
        })
    if input_dict.get('Debtor') == 1:
        factors.append({
            'factor': 'Student has pending institutional debt',
            'impact': 'Increases Dropout Probability',
            'category': 'Financial'
        })
    if input_dict.get('Curricular units approved', 0) < 5:
        factors.append({
            'factor': f"Low curricular units approved ({input_dict.get('Curricular units approved', 0)})",
            'impact': 'High Academic Backlog Risk',
            'category': 'Academic'
        })
    if input_dict.get('Curricular units grade', 0) >= 12.0:
        factors.append({
            'factor': f"High Academic Grade ({input_dict.get('Curricular units grade', 0)} / 20)",
            'impact': 'Strong Indicator of Graduation',
            'category': 'Academic'
        })
    if input_dict.get('Scholarship holder') == 1:
        factors.append({
            'factor': 'Scholarship Holder status',
            'impact': 'Promotes Educational Continuation & Completion',
            'category': 'Support'
        })
    if input_dict.get('Age at enrollment', 20) > 25:
        factors.append({
            'factor': f"Mature student enrollment age ({input_dict.get('Age at enrollment')})",
            'impact': 'Work-life/family balance pressure',
            'category': 'Demographic'
        })

    # If few rules triggered, add general top model features
    if len(factors) < 3:
        for feat in top_model_features[:3]:
            fname = feat['feature']
            val = input_dict.get(fname, 'N/A')
            factors.append({
                'factor': f"{fname}: {val}",
                'impact': f"Model Importance: {feat['importance'] * 100:.1f}%",
                'category': 'Model Weight'
            })
            
    return factors
