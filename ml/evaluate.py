import os
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

def evaluate_model(model, X_test, y_test, class_names):
    """
    Computes classification evaluation metrics for multiclass outcomes.
    """
    y_pred = model.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    precision_w = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall_w = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1_w = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    
    precision_m = precision_score(y_test, y_pred, average='macro', zero_division=0)
    recall_m = recall_score(y_test, y_pred, average='macro', zero_division=0)
    f1_m = f1_score(y_test, y_pred, average='macro', zero_division=0)
    
    cm = confusion_matrix(y_test, y_pred, labels=class_names)
    report = classification_report(y_test, y_pred, labels=class_names, output_dict=True, zero_division=0)
    
    return {
        'accuracy': round(float(accuracy), 4),
        'precision_weighted': round(float(precision_w), 4),
        'recall_weighted': round(float(recall_w), 4),
        'f1_weighted': round(float(f1_w), 4),
        'precision_macro': round(float(precision_m), 4),
        'recall_macro': round(float(recall_m), 4),
        'f1_macro': round(float(f1_m), 4),
        'confusion_matrix': cm.tolist(),
        'classification_report': report
    }

def plot_confusion_matrix(cm, class_names, output_path, model_name="Random Forest"):
    """
    Generates and saves a styled Confusion Matrix heatmap.
    """
    plt.figure(figsize=(7, 6))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=class_names, yticklabels=class_names,
        cbar=True, annot_kws={"size": 12, "weight": "bold"}
    )
    plt.title(f'Confusion Matrix - {model_name}', fontsize=14, pad=15, weight='bold', color='#1e3c72')
    plt.ylabel('Actual Outcome', fontsize=12, labelpad=10)
    plt.xlabel('Predicted Outcome', fontsize=12, labelpad=10)
    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()

def plot_model_comparison(comparison_results, output_path):
    """
    Plots a multi-metric bar chart comparing Random Forest, Decision Tree, and Logistic Regression.
    """
    models = list(comparison_results.keys())
    metrics = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted']
    metric_labels = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    
    import numpy as np
    x = np.arange(len(models))
    width = 0.18
    
    plt.figure(figsize=(9, 5.5))
    colors = ['#1e3c72', '#2a5298', '#4a90e2', '#00b4d8']
    
    for i, (metric, label, col) in enumerate(zip(metrics, metric_labels, colors)):
        vals = [comparison_results[m][metric] * 100 for m in models]
        rects = plt.bar(x + (i - 1.5) * width, vals, width, label=label, color=col)
        for rect in rects:
            height = rect.get_height()
            plt.annotate(
                f'{height:.1f}%',
                xy=(rect.get_x() + rect.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=8, weight='bold'
            )
            
    plt.title('Machine Learning Algorithm Performance Comparison', fontsize=14, pad=15, weight='bold', color='#1e3c72')
    plt.xlabel('Classification Model', fontsize=12, labelpad=10)
    plt.ylabel('Score (%)', fontsize=12, labelpad=10)
    plt.xticks(x, models, fontsize=11, weight='bold')
    plt.ylim(0, 105)
    plt.legend(loc='lower right', frameon=True)
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()

def plot_feature_importance(top_features, output_path):
    """
    Plots horizontal bar chart of top predictive features.
    """
    features = [f['feature'] for f in reversed(top_features)]
    importances = [f['importance'] * 100 for f in reversed(top_features)]
    
    plt.figure(figsize=(9, 5.5))
    bars = plt.barh(features, importances, color='#2a5298')
    plt.title('Top Contributing Features in Model Prediction', fontsize=14, pad=15, weight='bold', color='#1e3c72')
    plt.xlabel('Relative Importance (%)', fontsize=12, labelpad=10)
    
    for bar in bars:
        width = bar.get_width()
        plt.annotate(
            f'{width:.1f}%',
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(4, 0),
            textcoords="offset points",
            ha='left', va='center', fontsize=9, weight='bold'
        )
        
    plt.xlim(0, max(importances) * 1.25)
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()
