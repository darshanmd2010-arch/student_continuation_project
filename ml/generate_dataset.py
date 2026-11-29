import sys
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ml.preprocess import FEATURE_COLUMNS, TARGET_COLUMN


def generate_indian_higher_ed_dataset(n_samples: int = 5000, seed: int = 42) -> pd.DataFrame:
    """
    Generates a realistic, domain-grounded Indian Higher Education Continuation dataset
    across 16 academic, financial, family, and career attributes with 3 outcomes:
    'Continue', 'Not Continuing', and 'Undecided'.
    """
    rng = np.random.default_rng(seed)
    records = []

    qualifications = ['BCA', 'B.Sc (CS/IT)', 'B.Tech', 'B.Com', 'BBA', 'Other']
    qual_probs = [0.28, 0.24, 0.20, 0.12, 0.10, 0.06]
    college_types = ['Government', 'Aided', 'Private']
    college_probs = [0.30, 0.25, 0.45]
    genders = ['Male', 'Female', 'Other']
    gender_probs = [0.52, 0.47, 0.01]

    for i in range(n_samples):
        # Latent archetype helps induce realistic correlation across features with natural variance
        archetype = rng.choice(['continue', 'not_continuing', 'undecided'], p=[0.54, 0.29, 0.17])

        gender = rng.choice(genders, p=gender_probs)
        qual = rng.choice(qualifications, p=qual_probs)
        college_type = rng.choice(college_types, p=college_probs)

        if archetype == 'continue':
            age = int(np.clip(rng.normal(21.2, 1.3), 18, 28))
            gpa = round(float(np.clip(rng.normal(7.9, 0.85), 5.0, 10.0)), 2)
            attendance = round(float(np.clip(rng.normal(84.0, 7.5), 55.0, 100.0)), 1)
            backlogs = int(rng.choice([0, 1, 2, 3], p=[0.74, 0.18, 0.06, 0.02]))
            income = round(float(np.clip(rng.lognormal(mean=1.65, sigma=0.62), 1.2, 25.0)), 2)
            readiness = round(float(np.clip(rng.normal(74.0, 12.0), 30.0, 100.0)), 1)

            fin_diff = rng.choice(['None', 'Moderate', 'Severe'], p=[0.62, 0.30, 0.08])
            scholarship = rng.choice(['Yes', 'No'], p=[0.48, 0.52])
            need_work = rng.choice(['No', 'Yes'], p=[0.88, 0.12])
            fam_support = rng.choice(['High', 'Medium', 'Low'], p=[0.68, 0.27, 0.05])
            career_clarity = rng.choice(['Clear Goal', 'Exploring', 'Uncertain'], p=[0.72, 0.23, 0.05])
            mentoring = rng.choice(['Yes', 'No'], p=[0.65, 0.35])
            study_mode = rng.choice(['Regular', 'Distance / Online', 'Work-Integrated'], p=[0.78, 0.12, 0.10])

        elif archetype == 'not_continuing':
            age = int(np.clip(rng.normal(22.8, 2.2), 19, 34))
            gpa = round(float(np.clip(rng.normal(5.7, 1.15), 3.0, 9.2)), 2)
            attendance = round(float(np.clip(rng.normal(66.0, 11.5), 40.0, 96.0)), 1)
            backlogs = int(rng.choice([0, 1, 2, 3, 4, 5, 6], p=[0.18, 0.18, 0.22, 0.18, 0.12, 0.08, 0.04]))
            income = round(float(np.clip(rng.lognormal(mean=0.85, sigma=0.55), 0.8, 16.0)), 2)
            readiness = round(float(np.clip(rng.normal(34.0, 14.0), 5.0, 85.0)), 1)

            fin_diff = rng.choice(['None', 'Moderate', 'Severe'], p=[0.10, 0.34, 0.56])
            scholarship = rng.choice(['Yes', 'No'], p=[0.14, 0.86])
            need_work = rng.choice(['No', 'Yes'], p=[0.24, 0.76])
            fam_support = rng.choice(['High', 'Medium', 'Low'], p=[0.12, 0.34, 0.54])
            career_clarity = rng.choice(['Clear Goal', 'Exploring', 'Uncertain'], p=[0.18, 0.34, 0.48])
            mentoring = rng.choice(['Yes', 'No'], p=[0.20, 0.80])
            study_mode = rng.choice(['Regular', 'Distance / Online', 'Work-Integrated'], p=[0.28, 0.40, 0.32])

        else:  # undecided
            age = int(np.clip(rng.normal(21.8, 1.6), 19, 30))
            gpa = round(float(np.clip(rng.normal(6.65, 0.75), 4.5, 8.8)), 2)
            attendance = round(float(np.clip(rng.normal(74.5, 8.5), 50.0, 95.0)), 1)
            backlogs = int(rng.choice([0, 1, 2, 3], p=[0.42, 0.34, 0.18, 0.06]))
            income = round(float(np.clip(rng.lognormal(mean=1.25, sigma=0.55), 1.0, 18.0)), 2)
            readiness = round(float(np.clip(rng.normal(49.0, 11.5), 15.0, 85.0)), 1)

            fin_diff = rng.choice(['None', 'Moderate', 'Severe'], p=[0.22, 0.58, 0.20])
            scholarship = rng.choice(['Yes', 'No'], p=[0.24, 0.76])
            need_work = rng.choice(['No', 'Yes'], p=[0.62, 0.38])
            fam_support = rng.choice(['High', 'Medium', 'Low'], p=[0.26, 0.56, 0.18])
            career_clarity = rng.choice(['Clear Goal', 'Exploring', 'Uncertain'], p=[0.10, 0.38, 0.52])
            mentoring = rng.choice(['Yes', 'No'], p=[0.22, 0.78])
            study_mode = rng.choice(['Regular', 'Distance / Online', 'Work-Integrated'], p=[0.45, 0.32, 0.23])

        # Compute underlying propensity scores with realistic noise to assign final outcome
        # Score for Continuing vs Not Continuing vs Undecided
        cont_score = (
            (gpa - 6.5) * 1.15
            + (attendance - 74.0) * 0.045
            - backlogs * 0.75
            + (readiness - 50.0) * 0.045
            + (income - 4.0) * 0.12
            + (1.2 if scholarship == 'Yes' else 0.0)
            + (1.4 if fin_diff == 'None' else (0.1 if fin_diff == 'Moderate' else -1.9))
            + (-1.8 if need_work == 'Yes' else 0.6)
            + (1.3 if fam_support == 'High' else (0.2 if fam_support == 'Medium' else -1.5))
            + (1.4 if career_clarity == 'Clear Goal' else (0.1 if career_clarity == 'Exploring' else -0.7))
            + (0.8 if mentoring == 'Yes' else -0.2)
            + (0.4 if college_type == 'Government' else 0.0)
            + rng.normal(0, 0.85)
        )

        # Uncertainty tendency increases when career clarity is uncertain/exploring,
        # financial difficulty is moderate, mentoring is absent, and academic profile is borderline
        uncertainty_score = (
            (1.9 if career_clarity == 'Uncertain' else (0.8 if career_clarity == 'Exploring' else -1.2))
            + (1.1 if fin_diff == 'Moderate' else -0.4)
            + (0.9 if mentoring == 'No' else -0.7)
            + (0.7 if fam_support == 'Medium' else -0.3)
            + (0.9 if 5.8 <= gpa <= 7.4 else -0.6)
            + (0.6 if 35.0 <= readiness <= 62.0 else -0.5)
            - abs(cont_score) * 0.35
            + rng.normal(0, 0.65)
        )

        if uncertainty_score > 1.75 and -1.8 <= cont_score <= 2.3:
            target = 'Undecided'
        elif cont_score >= 0.45:
            target = 'Continue'
        else:
            target = 'Not Continuing'

        records.append({
            'Age': age,
            'Cumulative_GPA': gpa,
            'Attendance_Percentage': attendance,
            'Backlogs_Count': backlogs,
            'Family_Income_LPA': income,
            'Entrance_Exam_Readiness': readiness,
            'Gender': gender,
            'Current_Qualification': qual,
            'College_Type': college_type,
            'Scholarship_Eligible': scholarship,
            'Financial_Difficulty': fin_diff,
            'Need_To_Work_For_Family': need_work,
            'Family_Support': fam_support,
            'Career_Clarity': career_clarity,
            'Mentoring_Received': mentoring,
            'Preferred_Study_Mode': study_mode,
            TARGET_COLUMN: target
        })

    df = pd.DataFrame(records)[FEATURE_COLUMNS + [TARGET_COLUMN]]
    return df


if __name__ == '__main__':
    dest = BASE_DIR / 'dataset' / 'indian_higher_ed_ml_dataset.csv'
    dest.parent.mkdir(parents=True, exist_ok=True)
    df = generate_indian_higher_ed_dataset()
    df.to_csv(dest, index=False)
    print(f"Saved dataset to {dest} with shape {df.shape}")
    print(df[TARGET_COLUMN].value_counts())
