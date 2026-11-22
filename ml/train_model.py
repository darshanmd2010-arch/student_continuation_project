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

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression

from ml.preprocess import FEATURE_COLUMNS, TARGET_COLUMN, build_preprocessor
from ml.evaluate import (
    evaluate_model, plot_confusion_matrix, plot_model_comparison, plot_feature_importance
)
from ml.feature_importance import get_top_features

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_and_evaluate_all():
    """
    Executes the complete machine learning pipeline:
    1. Ingestion of historical student data
    2. Data validation and feature ordering
    3. Stratified split (80/20)
    4. Training & comparative evaluation of Random Forest, Decision Tree, and Logistic Regression
    5. Persistence of best model, preprocessor, metrics, and visualization artifacts
    """
    dataset_path = BASE_DIR / 'dataset' / 'historical_student_data.csv'
    if not dataset_path.exists():
        raise FileNotFoundError(f"Historical dataset not found at {dataset_path}")
        
    print(f"Loading historical student data from {dataset_path}...")
    df = pd.read_csv(dataset_path)
    print(f"Dataset shape: {df.shape}")
    print(f"Target distribution:\n{df[TARGET_COLUMN].value_counts()}")
    
    # Verify all 27 features exist
    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            raise KeyError(f"Required feature missing from historical dataset: '{col}'")
            
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    class_names = sorted(list(y.unique()))  # ['Dropout', 'Enrolled', 'Graduate']
    print(f"Target classes: {class_names}")
    
    # Stratified Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Training set: {X_train.shape[0]} samples | Testing set: {X_test.shape[0]} samples")
    
    # Candidate models
    classifiers = {
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42),
        'Decision Tree': DecisionTreeClassifier(max_depth=6, random_state=42),
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42)
    }
    
    results = {}
    fitted_pipelines = {}
    
    for name, clf in classifiers.items():
        print(f"\nTraining {name}...")
        pipe = Pipeline([
            ('preprocessor', build_preprocessor()),
            ('classifier', clf)
        ])
        pipe.fit(X_train, y_train)
        fitted_pipelines[name] = pipe
        
        metrics = evaluate_model(pipe, X_test, y_test, class_names)
        results[name] = metrics
        print(f"[{name}] Accuracy: {metrics['accuracy']:.4f} | F1-Score: {metrics['f1_weighted']:.4f} | Recall: {metrics['recall_weighted']:.4f}")
        
    # Select best model based on weighted F1-Score
    best_name = max(results, key=lambda k: results[k]['f1_weighted'])
    best_pipe = fitted_pipelines[best_name]
    best_metrics = results[best_name]
    print(f"\n========================================================")
    print(f"Best Performing Model: {best_name}")
    print(f"Accuracy: {best_metrics['accuracy'] * 100:.2f}% | F1-Score: {best_metrics['f1_weighted'] * 100:.2f}%")
    print(f"========================================================")
    
    # Extract feature importance from best classifier
    clf_step = best_pipe.named_steps['classifier']
    top_features = get_top_features(clf_step, n_top=10)
    
    # Plot and save visualization figures
    img_dir = BASE_DIR / 'static' / 'images'
    img_dir.mkdir(parents=True, exist_ok=True)
    
    print("Generating evaluation plots...")
    plot_model_comparison(results, img_dir / 'model_comparison.png')
    plot_confusion_matrix(
        np.array(best_metrics['confusion_matrix']),
        class_names,
        img_dir / 'confusion_matrix.png',
        model_name=best_name
    )
    if top_features:
        plot_feature_importance(top_features, img_dir / 'feature_importance.png')
        
    # Save model artifacts
    saved_model_dir = BASE_DIR / 'saved_models'
    saved_model_dir.mkdir(parents=True, exist_ok=True)
    model_save_path = saved_model_dir / 'student_model.joblib'
    
    artifacts = {
        'pipeline': best_pipe,
        'model_name': best_name,
        'class_names': class_names,
        'feature_columns': FEATURE_COLUMNS,
        'top_features': top_features,
        'metrics': best_metrics
    }
    joblib.dump(artifacts, model_save_path)
    print(f"Best model serialized successfully to {model_save_path}")
    
    # Save comprehensive metrics JSON
    metrics_save_path = saved_model_dir / 'model_metrics.json'
    full_metrics = {
        'best_model': best_name,
        'classes': class_names,
        'feature_columns': FEATURE_COLUMNS,
        'top_features': top_features,
        'models_comparison': results
    }
    with open(metrics_save_path, 'w', encoding='utf-8') as f:
        json.dump(full_metrics, f, indent=4)
    print(f"Evaluation metrics JSON saved to {metrics_save_path}")
    
    return full_metrics

if __name__ == '__main__':
    train_and_evaluate_all()
