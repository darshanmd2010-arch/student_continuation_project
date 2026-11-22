import math
import logging
import pandas as pd
from config import Config
from database.db_connection import execute_query, fetch_all, fetch_one, execute_many

logger = logging.getLogger(__name__)

ALL_ATTRIBUTES = [
    'Student_ID', 'Age', 'Gender', 'High_School_Type', 'High_School_Grade',
    'Entrance_Exam_Score', 'Previous_Qualification', 'Department', 'Semester',
    'Semesters_Completed', 'Cumulative_GPA', 'Number_of_Failed_Courses',
    'Attendance_Percentage', 'Academic_Performance', 'Family_Income_INR',
    'Scholarship_Holder', 'Financial_Assistance', 'Tuition_Fee_Status',
    'Debtor_Status', 'Father_Occupation', 'Father_Qualification',
    'Mother_Occupation', 'Mother_Qualification', 'Family_Support',
    'Student_Support_Program', 'Educational_Special_Needs', 'Disability',
    'Career_Change', 'Second_Career', 'Motivation', 'Student_Engagement',
    'Time_Management', 'Learning_Method', 'Mentoring_Support',
    'Higher_Education_Continuation', 'Dropout_Status'
]

ATTRIBUTE_OPTIONS = {
    'Gender': ['Male', 'Female'],
    'High_School_Type': ['Government', 'Private', 'Aided'],
    'Previous_Qualification': ['PUC/12th', 'Diploma', 'Other'],
    'Department': [
        'Computer Science', 'Management', 'Information Science',
        'Commerce', 'Science', 'Mechanical', 'Electronics', 'Civil'
    ],
    'Academic_Performance': ['Good', 'Average', 'Low', 'Very Low'],
    'Scholarship_Holder': ['Yes', 'No'],
    'Financial_Assistance': ['Yes', 'No'],
    'Tuition_Fee_Status': ['Up to Date', 'Delayed'],
    'Debtor_Status': ['Yes', 'No'],
    'Father_Occupation': ['Salaried', 'Farmer', 'Business', 'Professional', 'Daily Wage', 'Unemployed'],
    'Father_Qualification': ['Below 10th', '10th', '12th', 'Diploma', 'Graduate', 'Postgraduate'],
    'Mother_Occupation': ['Homemaker', 'Salaried', 'Farmer', 'Business', 'Daily Wage', 'Professional'],
    'Mother_Qualification': ['Below 10th', '10th', '12th', 'Diploma', 'Graduate', 'Postgraduate'],
    'Family_Support': ['High', 'Medium', 'Low'],
    'Student_Support_Program': ['Yes', 'No'],
    'Educational_Special_Needs': ['Yes', 'No'],
    'Disability': ['Yes', 'No'],
    'Career_Change': ['Yes', 'No'],
    'Second_Career': ['Yes', 'No'],
    'Motivation': ['High', 'Medium', 'Low'],
    'Student_Engagement': ['High', 'Medium', 'Low'],
    'Time_Management': ['Good', 'Average', 'Poor'],
    'Learning_Method': ['Self Study', 'Mixed', 'Online Learning', 'Group Study'],
    'Mentoring_Support': ['Yes', 'No'],
    'Higher_Education_Continuation': ['Yes', 'No']
}

def validate_student_data(form):
    """Validate student form inputs; returns tuple of (is_valid, errors, cleaned_data)."""
    errors = []
    data = {}

    student_id = form.get('Student_ID', '').strip()
    if not student_id:
        errors.append("Student ID is mandatory.")
    else:
        data['Student_ID'] = student_id.upper()

    # Numeric validations
    try:
        age = int(form.get('Age', 0))
        if age < 15 or age > 70:
            errors.append("Age must be between 15 and 70.")
        data['Age'] = age
    except (ValueError, TypeError):
        errors.append("Valid Age is required.")

    try:
        hs_grade = float(form.get('High_School_Grade', 0.0))
        if hs_grade < 0 or hs_grade > 100:
            errors.append("High School Grade must be between 0 and 100.")
        data['High_School_Grade'] = hs_grade
    except (ValueError, TypeError):
        errors.append("Valid High School Grade is required.")

    try:
        exam_score = float(form.get('Entrance_Exam_Score', 0.0))
        if exam_score < 0 or exam_score > 100:
            errors.append("Entrance Exam Score must be between 0 and 100.")
        data['Entrance_Exam_Score'] = exam_score
    except (ValueError, TypeError):
        errors.append("Valid Entrance Exam Score is required.")

    try:
        semester = int(form.get('Semester', 1))
        if semester < 1 or semester > 10:
            errors.append("Semester must be between 1 and 10.")
        data['Semester'] = semester
    except (ValueError, TypeError):
        errors.append("Valid Semester is required.")

    try:
        sem_comp = int(form.get('Semesters_Completed', 0))
        if sem_comp < 0 or sem_comp > 10:
            errors.append("Semesters Completed must be between 0 and 10.")
        data['Semesters_Completed'] = sem_comp
    except (ValueError, TypeError):
        errors.append("Valid Semesters Completed is required.")

    try:
        gpa = float(form.get('Cumulative_GPA', 0.0))
        if gpa < 0 or gpa > 10.0:
            errors.append("Cumulative GPA must be between 0.0 and 10.0.")
        data['Cumulative_GPA'] = gpa
    except (ValueError, TypeError):
        errors.append("Valid Cumulative GPA is required.")

    try:
        failed = int(form.get('Number_of_Failed_Courses', 0))
        if failed < 0:
            errors.append("Number of Failed Courses cannot be negative.")
        data['Number_of_Failed_Courses'] = failed
    except (ValueError, TypeError):
        errors.append("Valid Number of Failed Courses is required.")

    try:
        att = float(form.get('Attendance_Percentage', 0.0))
        if att < 0 or att > 100:
            errors.append("Attendance Percentage must be between 0 and 100.")
        data['Attendance_Percentage'] = att
    except (ValueError, TypeError):
        errors.append("Valid Attendance Percentage is required.")

    try:
        income = int(float(form.get('Family_Income_INR', 0)))
        if income < 0:
            errors.append("Family Income cannot be negative.")
        data['Family_Income_INR'] = income
    except (ValueError, TypeError):
        errors.append("Valid Family Income is required.")

    # Categorical dropdown validations
    for cat_field, allowed_opts in ATTRIBUTE_OPTIONS.items():
        val = form.get(cat_field, '').strip()
        if not val:
            errors.append(f"{cat_field.replace('_', ' ')} is required.")
        else:
            # Match case-insensitively
            matched = next((opt for opt in allowed_opts if opt.lower() == val.lower()), None)
            if matched:
                data[cat_field] = matched
            else:
                data[cat_field] = val  # preserve original if custom

    # Derive Dropout_Status from Higher_Education_Continuation to match original dataset meaning
    continuation = data.get('Higher_Education_Continuation', 'Yes')
    data['Dropout_Status'] = 'Continuing/Completed' if continuation == 'Yes' else 'Dropped Out'

    is_valid = len(errors) == 0
    return is_valid, errors, data

def add_student(cleaned_data):
    """Insert a new student record into MySQL."""
    cols = list(cleaned_data.keys())
    cols_str = ", ".join([f"`{c}`" for c in cols])
    placeholders = ", ".join(["%s"] * len(cols))
    sql = f"INSERT INTO students ({cols_str}) VALUES ({placeholders});"
    params = [cleaned_data[c] for c in cols]
    return execute_query(sql, params)

def update_student(student_id, cleaned_data):
    """Update an existing student record in MySQL."""
    cols = [c for c in cleaned_data.keys() if c != 'Student_ID']
    set_clause = ", ".join([f"`{c}` = %s" for c in cols])
    sql = f"UPDATE students SET {set_clause} WHERE Student_ID = %s;"
    params = [cleaned_data[c] for c in cols] + [student_id]
    return execute_query(sql, params)

def delete_student(student_id):
    """Delete a student record by Student_ID."""
    sql = "DELETE FROM students WHERE Student_ID = %s;"
    return execute_query(sql, (student_id,))

def get_student_by_id(student_id):
    """Retrieve single student record by Student_ID."""
    sql = "SELECT * FROM students WHERE Student_ID = %s;"
    return fetch_one(sql, (student_id,))

def get_students_paginated(page=1, per_page=25, search=None, department=None, continuation=None):
    """Retrieve paginated student records with optional search and filters."""
    where_clauses = []
    params = []

    if search:
        search_term = f"%{search.strip()}%"
        where_clauses.append("(Student_ID LIKE %s OR Department LIKE %s)")
        params.extend([search_term, search_term])

    if department:
        where_clauses.append("Department = %s")
        params.append(department)

    if continuation:
        where_clauses.append("Higher_Education_Continuation = %s")
        params.append(continuation)

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    # Count total matching
    count_sql = f"SELECT COUNT(*) AS total FROM students {where_sql};"
    count_res = fetch_one(count_sql, params)
    total_records = count_res['total'] if count_res else 0

    total_pages = max(1, math.ceil(total_records / per_page))
    page = max(1, min(page, total_pages))
    offset = (page - 1) * per_page

    data_sql = f"""
        SELECT * FROM students 
        {where_sql} 
        ORDER BY created_at DESC, Student_ID ASC 
        LIMIT %s OFFSET %s;
    """
    records = fetch_all(data_sql, params + [per_page, offset])

    return {
        'records': records,
        'page': page,
        'per_page': per_page,
        'total_records': total_records,
        'total_pages': total_pages
    }

def get_departments_list():
    """Get list of distinct departments currently in database."""
    sql = "SELECT DISTINCT Department FROM students ORDER BY Department ASC;"
    rows = fetch_all(sql)
    if rows:
        return [r['Department'] for r in rows if r['Department']]
    return ATTRIBUTE_OPTIONS['Department']
