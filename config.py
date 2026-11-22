import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    BASE_DIR = BASE_DIR
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mca-final-year-higher-education-continuation-ai-2026')
    
    # Database configuration (MySQL Server 8.0)
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', 3306))
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'Darshu#123')
    DB_NAME = os.environ.get('DB_NAME', 'student_continuation_db')
    
    # Dataset paths
    DATASET_DIR = BASE_DIR / 'dataset'
    HISTORICAL_DATASET_PATH = DATASET_DIR / 'historical_student_data.csv'
    ALL_STUDENTS_CSV = DATASET_DIR / 'all_students.csv'
    CONTINUE_STUDENTS_CSV = DATASET_DIR / 'continue_students.csv'
    NOT_CONTINUE_STUDENTS_CSV = DATASET_DIR / 'not_continue_students.csv'
    NOT_SURE_STUDENTS_CSV = DATASET_DIR / 'not_sure_students.csv'
    
    # Machine Learning persistence
    SAVED_MODEL_DIR = BASE_DIR / 'saved_models'
    MODEL_PATH = SAVED_MODEL_DIR / 'student_model.joblib'
    METRICS_PATH = SAVED_MODEL_DIR / 'model_metrics.json'
    
    # Directory paths
    EXPORTS_DIR = BASE_DIR / 'exports'
    STATIC_IMG_DIR = BASE_DIR / 'static' / 'images'
    
    # App Settings
    ITEMS_PER_PAGE = 15
    DEBUG = True
