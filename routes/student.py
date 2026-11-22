import json
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.database_models import StudentModel, DatasetSeparationModel
from modules.counselling import generate_student_counselling
from database.db_connection import execute_query, fetch_all

logger = logging.getLogger(__name__)
student_bp = Blueprint('student', __name__, url_prefix='/student')

# Complete catalog of selectable reasons mapped to categories
REASONS_CATALOG = {
    "Financial": [
        "Financial problems",
        "High college fees",
        "Family income is low",
        "Unable to afford education expenses",
        "Education loan problems",
        "Need to earn money"
    ],
    "Family": [
        "Family responsibilities",
        "Parents are not supporting higher education",
        "Marriage",
        "Family pressure",
        "Need to support family financially"
    ],
    "Academic": [
        "Poor academic performance",
        "Failed subjects",
        "Lack of interest in studies",
        "Difficulty understanding subjects",
        "Fear of examinations"
    ],
    "Employment": [
        "Want to get a job",
        "Already working",
        "Need immediate income",
        "Interested in starting a business",
        "Prefer government or private employment"
    ],
    "Personal": [
        "Health problems",
        "Personal problems",
        "Mental stress",
        "Lack of motivation"
    ],
    "Institutional": [
        "Not getting admission to preferred college",
        "Preferred course is unavailable",
        "Lack of educational facilities",
        "Lack of proper guidance"
    ],
    "Accessibility": [
        "College is too far away",
        "Transportation problems",
        "Accommodation problems",
        "Relocation difficulties"
    ],
    "Other": [
        "Peer influence",
        "Lack of awareness about higher education"
    ]
}

@student_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle student survey registration with dynamic conditional branching."""
    if request.method == 'POST':
        try:
            # 1. Collect Basic Information
            student_id = request.form.get('student_id', '').strip()
            if not student_id:
                student_id = StudentModel.generate_student_id()
                
            student_name = request.form.get('student_name', '').strip()
            age = int(request.form.get('age', 21))
            gender = request.form.get('gender', 'Male')
            email = request.form.get('email', '').strip()
            mobile_number = request.form.get('mobile_number', '').strip()
            address = request.form.get('address', '').strip()
            district = request.form.get('district', '').strip()
            state = request.form.get('state', 'Karnataka').strip()
            current_qualification = request.form.get('current_qualification', '').strip()
            college_name = request.form.get('college_name', '').strip()
            graduation_year = int(request.form.get('graduation_year', 2026))
            
            # 2. Decision Choice
            decision = request.form.get('higher_education_decision', 'Not Sure')
            if decision not in ['Yes', 'No', 'Not Sure']:
                decision = 'Not Sure'

            student_data = {
                'student_id': student_id,
                'student_name': student_name,
                'age': age,
                'gender': gender,
                'email': email,
                'mobile_number': mobile_number,
                'address': address,
                'district': district,
                'state': state,
                'current_qualification': current_qualification,
                'college_name': college_name,
                'graduation_year': graduation_year,
                'higher_education_decision': decision,
                'pref_course': None,
                'pref_degree': None,
                'pref_college_type': None,
                'pref_study_mode': None,
                'pref_location': None,
                'funding_source': None,
                'admission_status': None,
                'expected_admission_year': None,
                'continue_reason': None,
                'financial_problems_affecting': None,
                'need_to_work_for_family': None,
                'interested_if_financial_aid': None,
                'would_continue_if_scholarship': None,
                'support_encouraging_continuation': None,
                'additional_comments': None,
                'not_sure_uncertainty_reasons': None,
                'not_sure_financial_difficulties': None,
                'not_sure_career_guidance': None,
                'not_sure_interest_with_support': None,
                'not_sure_encouraging_factors': None
            }

            reasons_list = []

            # 3. Dynamic Form Handling
            if decision == 'Yes':
                student_data.update({
                    'pref_course': request.form.get('pref_course', '').strip(),
                    'pref_degree': request.form.get('pref_degree', 'MCA'),
                    'pref_college_type': request.form.get('pref_college_type', 'Government'),
                    'pref_study_mode': request.form.get('pref_study_mode', 'Regular'),
                    'pref_location': request.form.get('pref_location', 'Same City'),
                    'funding_source': request.form.get('funding_source', 'Family'),
                    'admission_status': request.form.get('admission_status', 'Not Applied'),
                    'expected_admission_year': int(request.form.get('expected_admission_year', 2026) or 2026),
                    'continue_reason': request.form.get('continue_reason', '').strip()
                })

            elif decision == 'No':
                # Collect selected categorized checkboxes
                selected_checkboxes = request.form.getlist('reasons')
                for chk in selected_checkboxes:
                    if '::' in chk:
                        cat, r_text = chk.split('::', 1)
                        reasons_list.append({'category': cat, 'reason': r_text})

                # Check custom other reason text
                other_reason_custom = request.form.get('other_reason_text', '').strip()
                if other_reason_custom:
                    reasons_list.append({'category': 'Other', 'reason': other_reason_custom})

                no_problem_financial = request.form.get('no_problem_financial') == 'yes'
                no_problem_family = request.form.get('no_problem_family') == 'yes'

                fin_affecting = request.form.get('financial_problems_affecting', 'No')
                if no_problem_financial:
                    reasons_list = [r for r in reasons_list if r['category'] != 'Financial']
                    fin_affecting = 'No'

                fam_work = request.form.get('need_to_work_for_family', 'No')
                if no_problem_family:
                    reasons_list = [r for r in reasons_list if r['category'] != 'Family']
                    fam_work = 'No'

                student_data.update({
                    'financial_problems_affecting': fin_affecting,
                    'need_to_work_for_family': fam_work,
                    'interested_if_financial_aid': 'No' if no_problem_financial else request.form.get('interested_if_financial_aid', 'No'),
                    'would_continue_if_scholarship': 'No' if no_problem_financial else request.form.get('would_continue_if_scholarship', 'No'),
                    'support_encouraging_continuation': request.form.get('support_encouraging_continuation', '').strip(),
                    'additional_comments': request.form.get('additional_comments', '').strip(),
                    'no_problem_financial': 'yes' if no_problem_financial else 'no',
                    'no_problem_family': 'yes' if no_problem_family else 'no'
                })

            else:  # Not Sure
                student_data.update({
                    'not_sure_uncertainty_reasons': request.form.get('not_sure_uncertainty_reasons', '').strip(),
                    'not_sure_financial_difficulties': request.form.get('not_sure_financial_difficulties', 'No'),
                    'not_sure_career_guidance': request.form.get('not_sure_career_guidance', 'No'),
                    'not_sure_interest_with_support': request.form.get('not_sure_interest_with_support', 'Maybe'),
                    'not_sure_encouraging_factors': request.form.get('not_sure_encouraging_factors', '').strip()
                })

            # Save in Master Table and Child Tables
            saved_id = StudentModel.register_student(student_data, reasons_list)

            # Generate and record initial counselling recommendation
            counsel = generate_student_counselling(student_data, reasons_list)
            try:
                execute_query(
                    """
                    INSERT INTO student_counselling_records (
                        student_id, decision, primary_category, identified_reasons,
                        recommendations, scholarship_guidance, career_pathways, counsellor_notes
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        saved_id,
                        decision,
                        counsel['primary_category'],
                        json.dumps([r['reason'] for r in reasons_list]),
                        json.dumps(counsel['recommendations']),
                        json.dumps(counsel['scholarships']),
                        json.dumps(counsel['pathways']),
                        counsel['personalized_text']
                    )
                )
            except Exception as ce:
                logger.error(f"Error persisting initial counselling record: {ce}")

            flash(f"Student record {saved_id} registered successfully!", "success")
            return redirect(url_for('student.success', student_id=saved_id))

        except Exception as e:
            logger.error(f"Error in student registration: {e}")
            flash(f"Registration failed: {str(e)}", "danger")

    # GET Request: Generate next candidate ID and display form
    next_id = StudentModel.generate_student_id()
    return render_template(
        'student_form.html',
        next_id=next_id,
        reasons_catalog=REASONS_CATALOG
    )

@student_bp.route('/success/<student_id>')
def success(student_id):
    """Display registration success page with initial counselling recommendations preview."""
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        flash("Student record not found.", "warning")
        return redirect(url_for('student.register'))

    counselling = generate_student_counselling(student, student.get('reasons', []))
    return render_template('student_success.html', student=student, counselling=counselling)
