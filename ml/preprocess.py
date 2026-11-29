import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer

# 16 Indian Higher Education Continuation Attributes
NUMERIC_FEATURES = [
    'Age',
    'Cumulative_GPA',
    'Attendance_Percentage',
    'Backlogs_Count',
    'Family_Income_LPA',
    'Entrance_Exam_Readiness'
]

CATEGORICAL_FEATURES = [
    'Gender',
    'Current_Qualification',
    'College_Type',
    'Scholarship_Eligible',
    'Financial_Difficulty',
    'Need_To_Work_For_Family',
    'Family_Support',
    'Career_Clarity',
    'Mentoring_Received',
    'Preferred_Study_Mode'
]

FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = 'Higher_Education_Decision'


def build_preprocessor():
    """
    Constructs a ColumnTransformer that scales continuous attributes
    and one-hot encodes structured categorical attributes.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), NUMERIC_FEATURES),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL_FEATURES)
        ],
        remainder='drop'
    )
    return preprocessor


def get_feature_names():
    """Return ordered raw feature list."""
    return FEATURE_COLUMNS
