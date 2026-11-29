import numpy as np
from ml.preprocess import NUMERIC_FEATURES, CATEGORICAL_FEATURES


def get_top_features(pipeline, n_top=10):
    """
    Extracts top important features from a fitted Pipeline(preprocessor, classifier),
    aggregating one-hot encoded categorical importances back to their original attribute names.
    """
    preprocessor = pipeline.named_steps['preprocessor']
    classifier = pipeline.named_steps['classifier']

    ohe = preprocessor.named_transformers_['cat']
    cat_encoded_names = list(ohe.get_feature_names_out(CATEGORICAL_FEATURES))
    all_transformed_names = list(NUMERIC_FEATURES) + cat_encoded_names

    if hasattr(classifier, 'feature_importances_'):
        raw_weights = classifier.feature_importances_
    elif hasattr(classifier, 'coef_'):
        raw_weights = np.mean(np.abs(classifier.coef_), axis=0)
        total = np.sum(raw_weights)
        if total > 0:
            raw_weights = raw_weights / total
    else:
        return []

    aggregated = {col: 0.0 for col in (NUMERIC_FEATURES + CATEGORICAL_FEATURES)}

    for idx, name in enumerate(all_transformed_names):
        w = float(raw_weights[idx])
        if name in NUMERIC_FEATURES:
            aggregated[name] += w
        else:
            # Match back to original categorical column name
            matched = False
            for cat_col in sorted(CATEGORICAL_FEATURES, key=len, reverse=True):
                if name.startswith(cat_col + '_'):
                    aggregated[cat_col] += w
                    matched = True
                    break
            if not matched:
                aggregated[name] = aggregated.get(name, 0.0) + w

    sorted_items = sorted(aggregated.items(), key=lambda x: x[1], reverse=True)
    return [
        {'feature': fname, 'importance': round(val, 4)}
        for fname, val in sorted_items[:n_top]
    ]


def explain_single_prediction(input_dict, top_model_features):
    """
    Provides transparent, domain-grounded factor explanations for a single Indian
    higher education continuation prediction.
    """
    factors = []

    gpa = float(input_dict.get('Cumulative_GPA', 0) or 0)
    attendance = float(input_dict.get('Attendance_Percentage', 0) or 0)
    backlogs = int(input_dict.get('Backlogs_Count', 0) or 0)
    income = float(input_dict.get('Family_Income_LPA', 0) or 0)
    readiness = float(input_dict.get('Entrance_Exam_Readiness', 0) or 0)
    fin_diff = str(input_dict.get('Financial_Difficulty', 'None'))
    need_work = str(input_dict.get('Need_To_Work_For_Family', 'No'))
    scholarship = str(input_dict.get('Scholarship_Eligible', 'No'))
    fam_support = str(input_dict.get('Family_Support', 'Medium'))
    career_clarity = str(input_dict.get('Career_Clarity', 'Exploring'))
    mentoring = str(input_dict.get('Mentoring_Received', 'No'))

    if fin_diff == 'Severe':
        factors.append({
            'factor': 'Severe Financial Difficulty Reported',
            'impact': 'Strong Barrier — High Discontinuation Risk',
            'category': 'Financial'
        })
    elif fin_diff == 'Moderate':
        factors.append({
            'factor': 'Moderate Financial Constraints',
            'impact': 'May Delay Continuation Without Aid',
            'category': 'Financial'
        })

    if need_work == 'Yes':
        factors.append({
            'factor': 'Immediate Family Earning Responsibility',
            'impact': 'Increases Probability of Not Continuing',
            'category': 'Family'
        })

    if scholarship == 'Yes':
        factors.append({
            'factor': 'Scholarship / Fee-Waiver Eligibility',
            'impact': 'Strongly Supports Continuation',
            'category': 'Financial Support'
        })

    if gpa >= 7.5:
        factors.append({
            'factor': f'Strong Cumulative GPA ({gpa:.2f} / 10)',
            'impact': 'Positive Academic Continuation Driver',
            'category': 'Academic'
        })
    elif gpa < 6.0:
        factors.append({
            'factor': f'Low Cumulative GPA ({gpa:.2f} / 10)',
            'impact': 'Academic Readiness Risk',
            'category': 'Academic'
        })

    if backlogs >= 2:
        factors.append({
            'factor': f'Active Academic Backlogs ({backlogs} subjects)',
            'impact': 'High Academic Progression Risk',
            'category': 'Academic'
        })

    if attendance < 70.0:
        factors.append({
            'factor': f'Low Attendance ({attendance:.1f}%)',
            'impact': 'Indicates Academic Disengagement',
            'category': 'Academic'
        })

    if fam_support == 'Low':
        factors.append({
            'factor': 'Low Family Support for PG Studies',
            'impact': 'Increases Risk of Discontinuation',
            'category': 'Family'
        })
    elif fam_support == 'High':
        factors.append({
            'factor': 'Strong Family Encouragement',
            'impact': 'Promotes Postgraduate Continuation',
            'category': 'Family'
        })

    if career_clarity == 'Uncertain':
        factors.append({
            'factor': 'Uncertain Postgraduate Career Goals',
            'impact': 'Drives Undecided / Hesitation Status',
            'category': 'Career Guidance'
        })
    elif career_clarity == 'Clear Goal':
        factors.append({
            'factor': f'Clear Career Goal & Readiness ({readiness:.0f}/100)',
            'impact': 'Strong Continuation Intent',
            'category': 'Career Guidance'
        })

    if mentoring == 'No' and career_clarity != 'Clear Goal':
        factors.append({
            'factor': 'No Faculty / Career Mentoring Received',
            'impact': 'Counselling Intervention Recommended',
            'category': 'Support'
        })

    if income > 0 and income < 3.0 and scholarship == 'No':
        factors.append({
            'factor': f'Low Family Income (₹{income:.1f} LPA) Without Scholarship',
            'impact': 'Needs NSP / State Post-Matric Scholarship',
            'category': 'Financial'
        })

    if len(factors) < 3 and top_model_features:
        for feat in top_model_features[:3]:
            fname = feat['feature']
            val = input_dict.get(fname, 'N/A')
            factors.append({
                'factor': f"{fname.replace('_', ' ')}: {val}",
                'impact': f"Model Weight: {feat['importance'] * 100:.1f}%",
                'category': 'Model Weight'
            })

    return factors[:6]
