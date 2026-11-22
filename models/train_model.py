import os
import json
import joblib
import logging
import datetime
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, classification_report
)

from config import Config
from database.db_connection import fetch_all

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

NUMERIC_FEATURES = [
    'Age', 'High_School_Grade', 'Entrance_Exam_Score', 'Semester',
    'Semesters_Completed', 'Cumulative_GPA', 'Number_of_Failed_Courses',
    'Attendance_Percentage', 'Family_Income_INR'
]

CATEGORICAL_FEATURES = [
    'Gender', 'High_School_Type', 'Previous_Qualification', 'Department',
    'Academic_Performance', 'Scholarship_Holder', 'Financial_Assistance',
    'Tuition_Fee_Status', 'Debtor_Status', 'Father_Occupation',
    'Father_Qualification', 'Mother_Occupation', 'Mother_Qualification',
    'Family_Support', 'Student_Support_Program', 'Educational_Special_Needs',
    'Disability', 'Career_Change', 'Second_Career', 'Motivation',
    'Student_Engagement', 'Time_Management', 'Learning_Method', 'Mentoring_Support'
]

TARGET_COL = 'Higher_Education_Continuation'
LEAKAGE_COLS = ['Student_ID', 'Dropout_Status', 'created_at', 'updated_at']

def load_data():
    """Load student data from MySQL database; fallback to CSV if database is empty."""
    try:
        sql = "SELECT * FROM students;"
        records = fetch_all(sql)
        if records and len(records) > 0:
            logger.info(f"Loaded {len(records)} records from MySQL database.")
            return pd.DataFrame(records)
    except Exception as e:
        logger.warning(f"Could not load data from MySQL: {e}. Falling back to CSV.")
    
    if Config.DATASET_PATH.exists():
        logger.info(f"Loaded dataset from CSV file {Config.DATASET_PATH}")
        return pd.read_csv(Config.DATASET_PATH)
    raise FileNotFoundError("No student dataset found in MySQL or CSV.")

def train_and_evaluate_models():
    """Complete ML Training Pipeline: Preprocessing, Multi-Model Training, Evaluation & Saving."""
    df = load_data()
    
    if len(df) < 50:
        raise ValueError("Insufficient data to train machine learning model (minimum 50 records required).")

    # Clean target
    df = df.dropna(subset=[TARGET_COL]).copy()
    y = df[TARGET_COL].astype(str).str.strip().apply(
        lambda val: 1 if val.lower() in ['yes', '1', 'true', 'continue'] else 0
    )

    # Clean features - strictly prevent leakage
    features_to_drop = [c for c in [TARGET_COL] + LEAKAGE_COLS if c in df.columns]
    X = df.drop(columns=features_to_drop)

    # Ensure required columns exist
    for col in NUMERIC_FEATURES:
        if col in X.columns:
            X[col] = pd.to_numeric(X[col], errors='coerce').fillna(X[col].median() if not X[col].isna().all() else 0)
        else:
            X[col] = 0.0

    for col in CATEGORICAL_FEATURES:
        if col in X.columns:
            X[col] = X[col].astype(str).str.strip().fillna('Unknown')
        else:
            X[col] = 'Unknown'

    X = X[NUMERIC_FEATURES + CATEGORICAL_FEATURES]

    # Train/Test Split (80/20 with stratification)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Build Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), NUMERIC_FEATURES),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL_FEATURES)
        ]
    )

    # Fit preprocessor on training data only
    preprocessor.fit(X_train)

    X_train_trans = preprocessor.transform(X_train)
    X_test_trans = preprocessor.transform(X_test)

    # Define Candidate Models
    models = {
        'Random Forest': RandomForestClassifier(
            n_estimators=120, max_depth=14, min_samples_split=4, random_state=42, n_jobs=-1
        ),
        'Decision Tree': DecisionTreeClassifier(
            max_depth=8, min_samples_split=10, min_samples_leaf=4, random_state=42
        ),
        'Logistic Regression': LogisticRegression(
            max_iter=1000, C=1.0, random_state=42
        )
    }

    results = {}
    best_model_name = None
    best_f1 = -1
    best_model_instance = None

    for name, clf in models.items():
        logger.info(f"Training {name}...")
        clf.fit(X_train_trans, y_train)
        y_pred = clf.predict(X_test_trans)
        y_proba = clf.predict_proba(X_test_trans)[:, 1] if hasattr(clf, 'predict_proba') else None

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        roc_auc = float(roc_auc_score(y_test, y_proba)) if y_proba is not None else 0.0
        cm = confusion_matrix(y_test, y_pred).tolist()

        results[name] = {
            'accuracy': round(acc * 100, 2),
            'precision': round(prec * 100, 2),
            'recall': round(rec * 100, 2),
            'f1_score': round(f1 * 100, 2),
            'roc_auc': round(roc_auc * 100, 2),
            'confusion_matrix': cm
        }
        logger.info(f"{name} -> Accuracy: {acc*100:.2f}%, F1: {f1*100:.2f}%, AUC: {roc_auc*100:.2f}%")

        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model_instance = clf

    # Extract Feature Importances if available on best model
    feature_names = (
        NUMERIC_FEATURES +
        list(preprocessor.named_transformers_['cat'].get_feature_names_out(CATEGORICAL_FEATURES))
    )
    
    top_features = []
    if hasattr(best_model_instance, 'feature_importances_'):
        importances = best_model_instance.feature_importances_
        indices = np.argsort(importances)[::-1][:15]
        top_features = [
            {'feature': feature_names[i], 'importance': round(float(importances[i]) * 100, 2)}
            for i in indices
        ]
    elif hasattr(best_model_instance, 'coef_'):
        coefs = np.abs(best_model_instance.coef_[0])
        indices = np.argsort(coefs)[::-1][:15]
        top_features = [
            {'feature': feature_names[i], 'importance': round(float(coefs[i]), 4)}
            for i in indices
        ]

    # Save Pipeline (combining preprocessor + best classifier)
    full_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', best_model_instance)
    ])

    Config.SAVED_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(full_pipeline, Config.MODEL_PATH)
    joblib.dump(preprocessor, Config.PREPROCESSOR_PATH)
    logger.info(f"Saved best model pipeline ({best_model_name}) to {Config.MODEL_PATH}")

    # Save Metrics Metadata
    metrics_data = {
        'best_model': best_model_name,
        'trained_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_samples': len(df),
        'train_samples': len(X_train),
        'test_samples': len(X_test),
        'continuation_count': int((y == 1).sum()),
        'non_continuation_count': int((y == 0).sum()),
        'models': results,
        'top_features': top_features,
        'feature_names': feature_names,
        'numeric_features': NUMERIC_FEATURES,
        'categorical_features': CATEGORICAL_FEATURES
    }

    with open(Config.METRICS_PATH, 'w', encoding='utf-8') as f:
        json.dump(metrics_data, f, indent=4)
    logger.info(f"Saved metrics to {Config.METRICS_PATH}")

    # Generate Visualization Plots
    generate_model_plots(results, best_model_name, results[best_model_name]['confusion_matrix'], top_features)

    return metrics_data

def generate_model_plots(results, best_model_name, cm, top_features):
    """Generate static plots for evaluation, comparison, and feature importance."""
    Config.STATIC_IMG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    # 1. Confusion Matrix Heatmap
    plt.figure(figsize=(6, 5))
    cm_array = np.array(cm)
    sns.heatmap(
        cm_array, annot=True, fmt='d', cmap='Purples', cbar=False,
        xticklabels=['Not Continue (0)', 'Continue (1)'],
        yticklabels=['Not Continue (0)', 'Continue (1)'],
        annot_kws={'size': 14, 'weight': 'bold'}
    )
    plt.title(f'Confusion Matrix - {best_model_name}', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.ylabel('Actual Label', fontsize=12)
    plt.tight_layout()
    plt.savefig(Config.STATIC_IMG_DIR / 'confusion_matrix.png', dpi=150)
    plt.close()

    # 2. Model Comparison Bar Chart
    plt.figure(figsize=(9, 5))
    model_names = list(results.keys())
    accuracies = [results[m]['accuracy'] for m in model_names]
    f1_scores = [results[m]['f1_score'] for m in model_names]
    precisions = [results[m]['precision'] for m in model_names]
    recalls = [results[m]['recall'] for m in model_names]

    x = np.arange(len(model_names))
    width = 0.2

    plt.bar(x - 1.5*width, accuracies, width, label='Accuracy %', color='#1a237e')
    plt.bar(x - 0.5*width, precisions, width, label='Precision %', color='#3949ab')
    plt.bar(x + 0.5*width, recalls, width, label='Recall %', color='#7e57c2')
    plt.bar(x + 1.5*width, f1_scores, width, label='F1-Score %', color='#ab47bc')

    plt.xlabel('Classification Models', fontsize=12, fontweight='bold')
    plt.ylabel('Score (%)', fontsize=12, fontweight='bold')
    plt.title('Performance Comparison of Classification Algorithms', fontsize=14, fontweight='bold', pad=15)
    plt.xticks(x, model_names, fontsize=11)
    plt.ylim(0, 110)
    plt.legend(loc='lower right', frameon=True)
    for i in range(len(model_names)):
        plt.text(x[i] - 1.5*width, accuracies[i] + 1, f"{accuracies[i]}", ha='center', fontsize=8)
        plt.text(x[i] + 1.5*width, f1_scores[i] + 1, f"{f1_scores[i]}", ha='center', fontsize=8)
    plt.tight_layout()
    plt.savefig(Config.STATIC_IMG_DIR / 'model_comparison.png', dpi=150)
    plt.close()

    # 3. Top Features Plot
    if top_features:
        plt.figure(figsize=(10, 6))
        feats = [f['feature'].replace('cat__', '').replace('num__', '') for f in top_features[:10]][::-1]
        vals = [f['importance'] for f in top_features[:10]][::-1]
        
        plt.barh(feats, vals, color='#5e35b1')
        plt.xlabel('Importance / Weight (%)', fontsize=12, fontweight='bold')
        plt.title(f'Top 10 Influential Factors for Continuation ({best_model_name})', fontsize=14, fontweight='bold', pad=15)
        plt.tight_layout()
        plt.savefig(Config.STATIC_IMG_DIR / 'feature_importance.png', dpi=150)
        plt.close()

if __name__ == '__main__':
    train_and_evaluate_models()
