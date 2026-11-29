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

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression

from ml.preprocess import FEATURE_COLUMNS, TARGET_COLUMN, build_preprocessor
from ml.generate_dataset import generate_indian_higher_ed_dataset
from ml.evaluate import (
    evaluate_model, plot_confusion_matrix, plot_model_comparison, plot_feature_importance
)
from ml.feature_importance import get_top_features

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def train_and_evaluate_all():
    """
    Executes the Indian Higher Education Continuation ML pipeline:
    1. Load (or generate if missing) indian_higher_ed_ml_dataset.csv (5,000 samples, 16 attributes)
    2. Stratified 80/20 split across 'Continue', 'Not Continuing', 'Undecided'
    3. Train & compare Random Forest, Decision Tree, and Logistic Regression
    4. Persist best model pipeline, metrics JSON, and evaluation charts
    """
    dataset_path = BASE_DIR / 'dataset' / 'indian_higher_ed_ml_dataset.csv'
    if not dataset_path.exists():
        print(f"Generating Indian Higher Education ML dataset at {dataset_path}...")
        df = generate_indian_higher_ed_dataset(n_samples=5000, seed=42)
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(dataset_path, index=False)
    else:
        print(f"Loading Indian Higher Education ML dataset from {dataset_path}...")
        df = pd.read_csv(dataset_path)

    print(f"Dataset shape: {df.shape}")
    print(f"Target distribution:\n{df[TARGET_COLUMN].value_counts()}")

    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            raise KeyError(f"Required feature missing from dataset: '{col}'")

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    class_names = sorted(list(y.unique()))  # ['Continue', 'Not Continuing', 'Undecided']
    print(f"Target classes: {class_names}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Training set: {X_train.shape[0]} samples | Testing set: {X_test.shape[0]} samples")

    classifiers = {
        'Random Forest': RandomForestClassifier(
            n_estimators=200, max_depth=14, min_samples_split=4,
            class_weight='balanced', random_state=42, n_jobs=-1
        ),
        'Decision Tree': DecisionTreeClassifier(
            max_depth=8, min_samples_split=8, class_weight='balanced', random_state=42
        ),
        'Logistic Regression': LogisticRegression(
            max_iter=1000, class_weight='balanced', random_state=42
        )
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
        print(
            f"[{name}] Accuracy: {metrics['accuracy']:.4f} | "
            f"F1-Score: {metrics['f1_weighted']:.4f} | Recall: {metrics['recall_weighted']:.4f}"
        )

    best_name = max(results, key=lambda k: results[k]['f1_weighted'])
    best_pipe = fitted_pipelines[best_name]
    best_metrics = results[best_name]
    print("\n========================================================")
    print(f"Best Performing Model: {best_name}")
    print(f"Accuracy: {best_metrics['accuracy'] * 100:.2f}% | F1-Score: {best_metrics['f1_weighted'] * 100:.2f}%")
    print("========================================================")

    top_features = get_top_features(best_pipe, n_top=10)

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

    metrics_save_path = saved_model_dir / 'model_metrics.json'
    full_metrics = {
        'best_model': best_name,
        'total_samples': int(len(df)),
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
