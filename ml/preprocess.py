import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer

# Exact 27 input features defined in project specifications
FEATURE_COLUMNS = [
    'Marital status',
    'Application mode',
    'Application order',
    'Course',
    'Daytime/evening attendance',
    'Previous qualification',
    'Nationality',
    "Mother's qualification",
    "Father's qualification",
    "Mother's occupation",
    "Father's occupation",
    'Displaced',
    'Educational special needs',
    'Debtor',
    'Tuition fees up to date',
    'Gender',
    'Scholarship holder',
    'Age at enrollment',
    'International',
    'Curricular units credited',
    'Curricular units enrolled',
    'Curricular units evaluations',
    'Curricular units approved',
    'Curricular units grade',
    'Unemployment rate',
    'Inflation rate',
    'GDP'
]

TARGET_COLUMN = 'Target'

# Continuous and scaled numerical attributes
NUMERIC_FEATURES = [
    'Age at enrollment',
    'Curricular units credited',
    'Curricular units enrolled',
    'Curricular units evaluations',
    'Curricular units approved',
    'Curricular units grade',
    'Unemployment rate',
    'Inflation rate',
    'GDP'
]

# Categorical and indicator attributes (standard integer encoded in UCI dataset)
CATEGORICAL_FEATURES = [
    col for col in FEATURE_COLUMNS if col not in NUMERIC_FEATURES
]

def build_preprocessor():
    """
    Constructs a ColumnTransformer that scales continuous attributes
    and passes through structured categorical attributes.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), NUMERIC_FEATURES),
            ('cat', 'passthrough', CATEGORICAL_FEATURES)
        ],
        remainder='drop'
    )
    return preprocessor

def get_feature_names():
    """Return ordered feature list."""
    return FEATURE_COLUMNS
