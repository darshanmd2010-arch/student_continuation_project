import logging
from flask import Blueprint, render_template, request, flash, redirect, url_for, Response
from models.database_models import StudentModel
from modules.counselling import generate_student_counselling
from modules.reports_generator import generate_student_pdf_report
from database.db_connection import fetch_all

logger = logging.getLogger(__name__)
counselling_bp = Blueprint('counselling', __name__, url_prefix='/counselling')

@counselling_bp.route('', methods=['GET'])
def counselling_view():
    """Interactive AI-Based Student Counselling and Recommendation Interface."""
    selected_id = request.args.get('student_id', '').strip()
    
    # Fetch list of recent students for the selector dropdown
    students_list = fetch_all(
        "SELECT student_id, student_name, current_qualification, higher_education_decision FROM all_students ORDER BY student_id ASC LIMIT 200"
    )

    student = None
    counselling_result = None

    if selected_id:
        student = StudentModel.get_student_by_id(selected_id)
        if student:
            counselling_result = generate_student_counselling(student, student.get('reasons', []))
        else:
            flash(f"Student ID '{selected_id}' not found.", "warning")
    elif students_list:
        # Default to the first student with 'No' decision to showcase barrier resolution
        non_cont = [s for s in students_list if s.get('higher_education_decision') == 'No']
        default_id = non_cont[0]['student_id'] if non_cont else students_list[0]['student_id']
        student = StudentModel.get_student_by_id(default_id)
        if student:
            selected_id = student['student_id']
            counselling_result = generate_student_counselling(student, student.get('reasons', []))

    return render_template(
        'counselling.html',
        students_list=students_list,
        selected_id=selected_id,
        student=student,
        counselling=counselling_result
    )

@counselling_bp.route('/print/<student_id>')
def print_counselling(student_id):
    """Render clean printable counselling letter for official records."""
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        flash("Student record not found.", "warning")
        return redirect(url_for('counselling.counselling_view'))

    counselling = generate_student_counselling(student, student.get('reasons', []))
    return render_template('print_counselling.html', student=student, counselling=counselling)

@counselling_bp.route('/pdf/<student_id>')
def download_pdf(student_id):
    """Generate and stream PDF counselling report."""
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        flash("Student record not found.", "warning")
        return redirect(url_for('counselling.counselling_view'))

    counselling = generate_student_counselling(student, student.get('reasons', []))
    pdf_bytes = generate_student_pdf_report(student, counselling)

    return Response(
        pdf_bytes,
        mimetype='application/pdf',
        headers={
            'Content-Disposition': f'attachment; filename="Counselling_Report_{student_id}.pdf"'
        }
    )
