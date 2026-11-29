import json
import logging
from flask import Blueprint, render_template, request, jsonify, flash
from ml.predict import HistoricalModelPredictor
from ml.preprocess import NUMERIC_FEATURES, CATEGORICAL_FEATURES
from models.database_models import StudentModel
from database.db_connection import fetch_all
from config import Config

logger = logging.getLogger(__name__)
prediction_bp = Blueprint('prediction', __name__, url_prefix='/prediction')

# Presets for instant interactive testing of all 3 Indian Higher Education outcomes
SAMPLE_PRESETS = {
    "likely_continue": {
        "name": "Motivated Merit Student (Probable Continue)",
        "data": {
            "Age": 21,
            "Gender": "Female",
            "Current_Qualification": "BCA",
            "College_Type": "Government",
            "Cumulative_GPA": 8.6,
            "Attendance_Percentage": 88.0,
            "Backlogs_Count": 0,
            "Entrance_Exam_Readiness": 82.0,
            "Family_Income_LPA": 5.5,
            "Financial_Difficulty": "None",
            "Scholarship_Eligible": "Yes",
            "Need_To_Work_For_Family": "No",
            "Family_Support": "High",
            "Career_Clarity": "Clear Goal",
            "Mentoring_Received": "Yes",
            "Preferred_Study_Mode": "Regular"
        }
    },
    "at_risk_discontinue": {
        "name": "Financially Strained Student (Probable Not Continuing)",
        "data": {
            "Age": 23,
            "Gender": "Male",
            "Current_Qualification": "B.Sc (CS/IT)",
            "College_Type": "Private",
            "Cumulative_GPA": 5.4,
            "Attendance_Percentage": 62.0,
            "Backlogs_Count": 3,
            "Entrance_Exam_Readiness": 25.0,
            "Family_Income_LPA": 1.8,
            "Financial_Difficulty": "Severe",
            "Scholarship_Eligible": "No",
            "Need_To_Work_For_Family": "Yes",
            "Family_Support": "Low",
            "Career_Clarity": "Uncertain",
            "Mentoring_Received": "No",
            "Preferred_Study_Mode": "Distance / Online"
        }
    },
    "undecided_borderline": {
        "name": "Career-Uncertain Student (Probable Undecided)",
        "data": {
            "Age": 22,
            "Gender": "Female",
            "Current_Qualification": "B.Com",
            "College_Type": "Aided",
            "Cumulative_GPA": 6.6,
            "Attendance_Percentage": 74.0,
            "Backlogs_Count": 1,
            "Entrance_Exam_Readiness": 46.0,
            "Family_Income_LPA": 3.4,
            "Financial_Difficulty": "Moderate",
            "Scholarship_Eligible": "No",
            "Need_To_Work_For_Family": "No",
            "Family_Support": "Medium",
            "Career_Clarity": "Uncertain",
            "Mentoring_Received": "No",
            "Preferred_Study_Mode": "Regular"
        }
    }
}


def map_registered_student_to_features(student: dict) -> dict:
    """
    Maps a registered MySQL all_students record (and its reasons) into the
    16 ML input features for interactive continuation risk evaluation.
    """
    decision = (student.get('higher_education_decision') or '').strip()
    reasons = student.get('reasons') or []
    reason_cats = {r.get('category', '') for r in reasons}
    reason_texts = " ".join((r.get('reason') or '').lower() for r in reasons)

    # Qualification mapping
    raw_qual = (student.get('current_qualification') or '').lower()
    if 'bca' in raw_qual:
        qual = 'BCA'
    elif 'b.tech' in raw_qual or 'b.e' in raw_qual:
        qual = 'B.Tech'
    elif 'b.sc' in raw_qual or 'science' in raw_qual:
        qual = 'B.Sc (CS/IT)'
    elif 'b.com' in raw_qual:
        qual = 'B.Com'
    elif 'bba' in raw_qual:
        qual = 'BBA'
    else:
        qual = 'Other'

    # College type inference
    college_name = (student.get('college_name') or '').lower()
    pref_ctype = (student.get('pref_college_type') or '').lower()
    if 'government' in college_name or 'govt' in college_name or 'university' in college_name or 'government' in pref_ctype:
        college_type = 'Government'
    elif 'aided' in college_name or 'aided' in pref_ctype:
        college_type = 'Aided'
    else:
        college_type = 'Private'

    gender = student.get('gender') or 'Male'
    if gender not in ('Male', 'Female', 'Other'):
        gender = 'Other'

    age = int(student.get('age') or 21)

    # Study mode mapping
    pref_mode = (student.get('pref_study_mode') or '').lower()
    if 'distance' in pref_mode or 'online' in pref_mode:
        study_mode = 'Distance / Online'
    elif 'part' in pref_mode or 'evening' in pref_mode or 'work' in pref_mode:
        study_mode = 'Work-Integrated'
    else:
        study_mode = 'Regular'

    # Decision & barrier-aware feature mapping
    fin_affecting = (student.get('financial_problems_affecting') or '').strip().lower()
    need_work_raw = (student.get('need_to_work_for_family') or '').strip().lower()
    schol_willing = (student.get('would_continue_if_scholarship') or '').strip().lower()
    funding = (student.get('funding_source') or '').lower()
    ns_fin = (student.get('not_sure_financial_difficulties') or '').strip().lower()
    ns_guidance = (student.get('not_sure_career_guidance') or '').strip().lower()

    if decision == 'Yes':
        fin_diff = 'Moderate' if 'loan' in funding else 'None'
        need_work = 'No'
        scholarship = 'Yes' if ('scholarship' in funding or 'merit' in funding) else 'No'
        fam_support = 'High'
        career_clarity = 'Clear Goal'
        mentoring = 'Yes'
        gpa = 8.1
        attendance = 86.0
        backlogs = 0
        income = 5.0
        readiness = 76.0
    elif decision == 'No':
        has_fin = fin_affecting == 'yes' or 'Financial' in reason_cats
        has_fam = 'Family' in reason_cats or need_work_raw == 'yes'
        has_acad = 'Academic' in reason_cats or 'backlog' in reason_texts or 'poor academic' in reason_texts

        fin_diff = 'Severe' if has_fin else 'Moderate'
        need_work = 'Yes' if (need_work_raw == 'yes' or 'Employment' in reason_cats or 'earn' in reason_texts) else 'No'
        scholarship = 'Yes' if schol_willing == 'yes' else 'No'
        fam_support = 'Low' if (has_fam or 'parents are not supporting' in reason_texts) else 'Medium'
        career_clarity = 'Uncertain' if ('Personal' in reason_cats or 'lack of interest' in reason_texts) else 'Exploring'
        mentoring = 'No'
        gpa = 5.6 if has_acad else 6.4
        attendance = 64.0 if has_acad else 73.0
        backlogs = 3 if has_acad else 1
        income = 1.9 if has_fin else 3.5
        readiness = 28.0
    else:  # Not Sure
        fin_diff = 'Moderate' if ns_fin == 'yes' else 'None'
        need_work = 'No'
        scholarship = 'Yes' if (student.get('not_sure_interest_with_support') or '').strip().lower() == 'yes' else 'No'
        fam_support = 'Medium'
        career_clarity = 'Uncertain'
        mentoring = 'No' if ns_guidance in ('no', '') else 'Yes'
        gpa = 6.7
        attendance = 75.0
        backlogs = 1
        income = 3.2
        readiness = 46.0

    return {
        'Age': age,
        'Gender': gender,
        'Current_Qualification': qual,
        'College_Type': college_type,
        'Cumulative_GPA': gpa,
        'Attendance_Percentage': attendance,
        'Backlogs_Count': backlogs,
        'Entrance_Exam_Readiness': readiness,
        'Family_Income_LPA': income,
        'Financial_Difficulty': fin_diff,
        'Scholarship_Eligible': scholarship,
        'Need_To_Work_For_Family': need_work,
        'Family_Support': fam_support,
        'Career_Clarity': career_clarity,
        'Mentoring_Received': mentoring,
        'Preferred_Study_Mode': study_mode
    }


@prediction_bp.route('', methods=['GET', 'POST'])
def prediction_view():
    """Machine learning prediction interface for Indian Higher Education Continuation outcomes."""
    prediction_result = None
    input_values = SAMPLE_PRESETS['likely_continue']['data'].copy()
    student_ref = "Sample Evaluation Student"
    selected_student_id = request.args.get('student_id', '').strip()

    # Fetch registered students from MySQL for selector dropdown
    students_list = []
    try:
        students_list = fetch_all(
            "SELECT student_id, student_name, current_qualification, higher_education_decision "
            "FROM all_students ORDER BY student_id ASC LIMIT 200"
        )
    except Exception as e:
        logger.warning(f"Could not fetch students list for prediction dropdown: {e}")

    # Load persisted metrics if available
    metrics_data = {}
    if Config.METRICS_PATH.exists():
        with open(Config.METRICS_PATH, 'r', encoding='utf-8') as f:
            metrics_data = json.load(f)

    if request.method == 'GET' and selected_student_id:
        try:
            student = StudentModel.get_student_by_id(selected_student_id)
            if student:
                input_values = map_registered_student_to_features(student)
                student_ref = f"{student['student_id']} - {student['student_name']}"
            else:
                flash(f"Student ID '{selected_student_id}' not found.", "warning")
        except Exception as e:
            logger.warning(f"Could not load student {selected_student_id}: {e}")

    if request.method == 'POST':
        try:
            student_ref = request.form.get('student_ref', 'Evaluated Student').strip() or 'Evaluated Student'
            selected_student_id = request.form.get('selected_student_id', '').strip()

            form_data = {}
            for field in NUMERIC_FEATURES:
                raw_val = request.form.get(field, input_values.get(field, 0))
                if field in ('Age', 'Backlogs_Count'):
                    form_data[field] = int(float(raw_val))
                else:
                    form_data[field] = float(raw_val)

            for field in CATEGORICAL_FEATURES:
                form_data[field] = request.form.get(field, input_values.get(field, '')).strip()

            input_values = form_data
            prediction_result = HistoricalModelPredictor.predict(
                input_data=form_data,
                student_ref=student_ref,
                log_to_db=True
            )
            flash("Prediction executed successfully using trained Machine Learning Pipeline!", "success")

        except Exception as e:
            logger.error(f"Error during ML prediction: {e}")
            flash(f"Prediction error: {str(e)}", "danger")

    return render_template(
        'prediction.html',
        prediction_result=prediction_result,
        input_values=input_values,
        student_ref=student_ref,
        selected_student_id=selected_student_id,
        students_list=students_list,
        metrics=metrics_data,
        presets=SAMPLE_PRESETS
    )


@prediction_bp.route('/api/preset/<preset_key>')
def get_preset_api(preset_key):
    """API endpoint to fetch JSON preset values for interactive auto-fill."""
    if preset_key in SAMPLE_PRESETS:
        return jsonify(SAMPLE_PRESETS[preset_key])
    return jsonify({'error': 'Preset not found'}), 404


@prediction_bp.route('/api/student/<student_id>')
def get_student_features_api(student_id):
    """API endpoint to fetch mapped ML features for a registered student in MySQL."""
    try:
        student = StudentModel.get_student_by_id(student_id)
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        mapped = map_registered_student_to_features(student)
        return jsonify({
            'student_id': student['student_id'],
            'name': f"{student['student_id']} - {student['student_name']}",
            'recorded_decision': student.get('higher_education_decision'),
            'data': mapped
        })
    except Exception as e:
        logger.error(f"Error mapping student {student_id}: {e}")
        return jsonify({'error': str(e)}), 500
