import logging
from functools import wraps
from pathlib import Path
from flask import (
    Blueprint, render_template, request, redirect, url_for,
    flash, session, send_file, Response, jsonify
)
from models.database_models import StudentModel, DatasetSeparationModel, AdminModel
from modules.counselling import generate_student_counselling
from modules.reports_generator import generate_student_pdf_report
from database.db_connection import fetch_all, fetch_one
from config import Config

logger = logging.getLogger(__name__)
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to protect administrative endpoints."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash("Please sign in to access the administrator portal.", "warning")
            return redirect(url_for('admin.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Administrator authentication."""
    if session.get('admin_logged_in'):
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        admin = AdminModel.verify_login(username, password)
        if admin:
            session['admin_logged_in'] = True
            session['admin_user'] = admin['username']
            session['admin_name'] = admin['full_name']
            flash(f"Welcome back, {admin['full_name']}!", "success")
            next_url = request.args.get('next')
            return redirect(next_url or url_for('admin.dashboard'))
        else:
            flash("Invalid administrator credentials. Please try again.", "danger")

    return render_template('admin_login.html')

@admin_bp.route('/logout')
def logout():
    """Sign out administrator and clear session."""
    session.clear()
    flash("Administrator session logged out safely.", "info")
    return redirect(url_for('home.index'))

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Executive admin dashboard with summary metrics and recent registrations."""
    summary = StudentModel.get_dashboard_summary()

    # Search, filter, sort and pagination parameters
    search = request.args.get('search', '').strip()
    decision = request.args.get('decision', '').strip()
    sort_by = request.args.get('sort_by', 'created_at')
    sort_dir = request.args.get('sort_dir', 'DESC')
    page = int(request.args.get('page', 1))

    paginated_data = StudentModel.get_students_paginated(
        search=search,
        decision=decision,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        per_page=12
    )

    return render_template(
        'dashboard.html',
        summary=summary,
        data=paginated_data,
        search=search,
        decision=decision,
        sort_by=sort_by,
        sort_dir=sort_dir
    )

@admin_bp.route('/students')
@admin_required
def students_list():
    """Comprehensive student directory with full filters."""
    search = request.args.get('search', '').strip()
    decision = request.args.get('decision', '').strip()
    sort_by = request.args.get('sort_by', 'created_at')
    sort_dir = request.args.get('sort_dir', 'DESC')
    page = int(request.args.get('page', 1))

    paginated_data = StudentModel.get_students_paginated(
        search=search,
        decision=decision,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        per_page=15
    )

    summary = StudentModel.get_dashboard_summary()
    return render_template(
        'students.html',
        summary=summary,
        data=paginated_data,
        search=search,
        decision=decision,
        sort_by=sort_by,
        sort_dir=sort_dir
    )

@admin_bp.route('/student/<student_id>')
@admin_required
def view_student(student_id):
    """View complete individual student profile with categorized reasons and counselling."""
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        flash("Student record not found.", "warning")
        return redirect(url_for('admin.students_list'))

    counselling = generate_student_counselling(student, student.get('reasons', []))
    return render_template('student_detail.html', student=student, counselling=counselling)

@admin_bp.route('/student/<student_id>/delete', methods=['POST'])
@admin_required
def delete_student(student_id):
    """Delete student record from master database and refresh datasets."""
    try:
        StudentModel.delete_student(student_id)
        flash(f"Student record {student_id} was removed and datasets updated.", "success")
    except Exception as e:
        logger.error(f"Error deleting student: {e}")
        flash(f"Error deleting student: {str(e)}", "danger")

    return redirect(request.referrer or url_for('admin.students_list'))

@admin_bp.route('/reports')
@admin_required
def reports():
    """Reports and Dataset Export module."""
    summary = StudentModel.get_dashboard_summary()
    
    # Check dataset files existence & size
    datasets_info = {
        'all': {
            'name': 'all_students.csv',
            'exists': Config.ALL_STUDENTS_CSV.exists(),
            'size': Config.ALL_STUDENTS_CSV.stat().st_size if Config.ALL_STUDENTS_CSV.exists() else 0,
            'count': summary['total_registered']
        },
        'continue': {
            'name': 'continue_students.csv',
            'exists': Config.CONTINUE_STUDENTS_CSV.exists(),
            'size': Config.CONTINUE_STUDENTS_CSV.stat().st_size if Config.CONTINUE_STUDENTS_CSV.exists() else 0,
            'count': summary['students_continuing']
        },
        'not_continue': {
            'name': 'not_continue_students.csv',
            'exists': Config.NOT_CONTINUE_STUDENTS_CSV.exists(),
            'size': Config.NOT_CONTINUE_STUDENTS_CSV.stat().st_size if Config.NOT_CONTINUE_STUDENTS_CSV.exists() else 0,
            'count': summary['students_not_continuing']
        },
        'not_sure': {
            'name': 'not_sure_students.csv',
            'exists': Config.NOT_SURE_STUDENTS_CSV.exists(),
            'size': Config.NOT_SURE_STUDENTS_CSV.stat().st_size if Config.NOT_SURE_STUDENTS_CSV.exists() else 0,
            'count': summary['students_not_sure']
        }
    }

    recent_students = fetch_all("SELECT * FROM all_students ORDER BY created_at DESC LIMIT 10")
    return render_template(
        'reports.html',
        summary=summary,
        datasets=datasets_info,
        recent_students=recent_students
    )

@admin_bp.route('/export/csv/<dataset_type>')
@admin_required
def export_csv(dataset_type):
    """Download specific separated CSV dataset."""
    type_map = {
        'all': (Config.ALL_STUDENTS_CSV, 'all_students.csv'),
        'continue': (Config.CONTINUE_STUDENTS_CSV, 'continue_students.csv'),
        'not_continue': (Config.NOT_CONTINUE_STUDENTS_CSV, 'not_continue_students.csv'),
        'not_sure': (Config.NOT_SURE_STUDENTS_CSV, 'not_sure_students.csv')
    }

    if dataset_type not in type_map:
        flash("Invalid dataset type requested.", "danger")
        return redirect(url_for('admin.reports'))

    file_path, filename = type_map[dataset_type]
    
    # Ensure file exists or trigger re-separation
    if not file_path.exists():
        DatasetSeparationModel.export_separated_datasets()

    return send_file(
        str(file_path),
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

@admin_bp.route('/refresh-datasets', methods=['POST'])
@admin_required
def refresh_datasets():
    """Manual trigger to regenerate all 4 separated datasets from MySQL."""
    try:
        counts = DatasetSeparationModel.export_separated_datasets()
        flash(f"Datasets successfully refreshed from MySQL: {counts}", "success")
    except Exception as e:
        logger.error(f"Error refreshing datasets: {e}")
        flash(f"Failed to refresh datasets: {str(e)}", "danger")

    return redirect(url_for('admin.reports'))

@admin_bp.route('/student/<student_id>/pdf')
@admin_required
def download_student_pdf(student_id):
    """Generate and download individual student counselling PDF dossier."""
    student = StudentModel.get_student_by_id(student_id)
    if not student:
        flash("Student record not found.", "warning")
        return redirect(url_for('admin.students_list'))

    counselling = generate_student_counselling(student, student.get('reasons', []))
    pdf_bytes = generate_student_pdf_report(student, counselling)

    return Response(
        pdf_bytes,
        mimetype='application/pdf',
        headers={
            'Content-Disposition': f'attachment; filename="Counselling_Report_{student_id}.pdf"'
        }
    )
