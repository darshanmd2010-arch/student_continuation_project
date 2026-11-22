import os
import csv
import logging
from datetime import datetime
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from database.db_connection import get_db_connection, execute_query, execute_many, fetch_all, fetch_one
from config import Config

logger = logging.getLogger(__name__)

class StudentModel:
    @staticmethod
    def generate_student_id():
        """Generate a sequential, collision-free Student ID: STU20260001, STU20260002, etc."""
        current_year = datetime.now().year
        row = fetch_one("SELECT COUNT(*) AS cnt FROM all_students")
        count = (row['cnt'] if row else 0) + 1
        
        # Verify uniqueness
        while True:
            candidate = f"STU{current_year}{count:04d}"
            exists = fetch_one("SELECT student_id FROM all_students WHERE student_id = %s", (candidate,))
            if not exists:
                return candidate
            count += 1

    @staticmethod
    def register_student(student_data, reasons_list=None):
        """
        Store the complete student record into the master table 'all_students',
        and store any selected discontinuation reasons in 'student_not_continue_reasons'.
        Then automatically refresh separated CSV datasets.
        """
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                # 1. Insert into master table all_students
                sql_master = """
                INSERT INTO all_students (
                    student_id, student_name, age, gender, email, mobile_number,
                    address, district, state, current_qualification, college_name,
                    graduation_year, higher_education_decision,
                    pref_course, pref_degree, pref_college_type, pref_study_mode,
                    pref_location, funding_source, admission_status, expected_admission_year, continue_reason,
                    financial_problems_affecting, need_to_work_for_family, interested_if_financial_aid,
                    would_continue_if_scholarship, support_encouraging_continuation, additional_comments,
                    not_sure_uncertainty_reasons, not_sure_financial_difficulties, not_sure_career_guidance,
                    not_sure_interest_with_support, not_sure_encouraging_factors
                ) VALUES (
                    %(student_id)s, %(student_name)s, %(age)s, %(gender)s, %(email)s, %(mobile_number)s,
                    %(address)s, %(district)s, %(state)s, %(current_qualification)s, %(college_name)s,
                    %(graduation_year)s, %(higher_education_decision)s,
                    %(pref_course)s, %(pref_degree)s, %(pref_college_type)s, %(pref_study_mode)s,
                    %(pref_location)s, %(funding_source)s, %(admission_status)s, %(expected_admission_year)s, %(continue_reason)s,
                    %(financial_problems_affecting)s, %(need_to_work_for_family)s, %(interested_if_financial_aid)s,
                    %(would_continue_if_scholarship)s, %(support_encouraging_continuation)s, %(additional_comments)s,
                    %(not_sure_uncertainty_reasons)s, %(not_sure_financial_difficulties)s, %(not_sure_career_guidance)s,
                    %(not_sure_interest_with_support)s, %(not_sure_encouraging_factors)s
                )
                """
                cur.execute(sql_master, student_data)

                # 2. Insert categorized reasons if decision is 'No'
                if student_data.get('higher_education_decision') == 'No' and reasons_list:
                    sql_reason = """
                    INSERT INTO student_not_continue_reasons (student_id, category, reason)
                    VALUES (%s, %s, %s)
                    """
                    reason_params = [(student_data['student_id'], r['category'], r['reason']) for r in reasons_list]
                    cur.executemany(sql_reason, reason_params)

            conn.commit()
            logger.info(f"Successfully registered student {student_data['student_id']}")
        except Exception as e:
            conn.rollback()
            logger.error(f"Error registering student: {e}")
            raise
        finally:
            conn.close()

        # Automatic Dataset Separation: Re-export CSVs from MySQL
        try:
            DatasetSeparationModel.export_separated_datasets()
        except Exception as e:
            logger.error(f"Failed to auto-export datasets after registration: {e}")

        return student_data['student_id']

    @staticmethod
    def get_student_by_id(student_id):
        """Retrieve complete student details, reasons, and counselling records."""
        student = fetch_one("SELECT * FROM all_students WHERE student_id = %s", (student_id,))
        if not student:
            return None
            
        reasons = fetch_all(
            "SELECT category, reason FROM student_not_continue_reasons WHERE student_id = %s ORDER BY category",
            (student_id,)
        )
        counselling = fetch_all(
            "SELECT * FROM student_counselling_records WHERE student_id = %s ORDER BY generated_at DESC",
            (student_id,)
        )
        student['reasons'] = reasons
        student['counselling'] = counselling
        return student

    @staticmethod
    def get_students_paginated(search=None, decision=None, sort_by='created_at', sort_dir='DESC', page=1, per_page=15):
        """Retrieve paginated student list with filtering and search."""
        allowed_sort = {
            'created_at': 'created_at',
            'student_id': 'student_id',
            'student_name': 'student_name',
            'graduation_year': 'graduation_year',
            'higher_education_decision': 'higher_education_decision'
        }
        order_col = allowed_sort.get(sort_by, 'created_at')
        direction = 'ASC' if sort_dir.upper() == 'ASC' else 'DESC'

        conditions = []
        params = []

        if search:
            conditions.append(
                "(student_id LIKE %s OR student_name LIKE %s OR email LIKE %s OR college_name LIKE %s OR district LIKE %s)"
            )
            term = f"%{search}%"
            params.extend([term, term, term, term, term])

        if decision and decision in ['Yes', 'No', 'Not Sure']:
            conditions.append("higher_education_decision = %s")
            params.append(decision)

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        # Total count
        count_sql = f"SELECT COUNT(*) AS total FROM all_students {where_clause}"
        count_res = fetch_one(count_sql, tuple(params))
        total_records = count_res['total'] if count_res else 0

        # Paginated items
        offset = (page - 1) * per_page
        query_sql = f"""
            SELECT * FROM all_students 
            {where_clause} 
            ORDER BY {order_col} {direction} 
            LIMIT %s OFFSET %s
        """
        query_params = tuple(params) + (per_page, offset)
        students = fetch_all(query_sql, query_params)

        total_pages = max(1, (total_records + per_page - 1) // per_page)
        return {
            'students': students,
            'total_records': total_records,
            'total_pages': total_pages,
            'current_page': page,
            'per_page': per_page
        }

    @staticmethod
    def delete_student(student_id):
        """Delete student and cascaded records, then re-export separated datasets."""
        res = execute_query("DELETE FROM all_students WHERE student_id = %s", (student_id,))
        DatasetSeparationModel.export_separated_datasets()
        return res

    @staticmethod
    def get_dashboard_summary():
        """Calculate overall dashboard statistics directly from MySQL."""
        total_res = fetch_one("SELECT COUNT(*) AS total FROM all_students")
        total = total_res['total'] if total_res else 0

        yes_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'Yes'")
        continuing = yes_res['cnt'] if yes_res else 0

        no_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'No'")
        not_continuing = no_res['cnt'] if no_res else 0

        not_sure_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'Not Sure'")
        not_sure = not_sure_res['cnt'] if not_sure_res else 0

        pct_continuing = round((continuing / total * 100), 2) if total > 0 else 0.0
        pct_not_continuing = round((not_continuing / total * 100), 2) if total > 0 else 0.0
        pct_not_sure = round((not_sure / total * 100), 2) if total > 0 else 0.0

        return {
            'total_registered': total,
            'students_continuing': continuing,
            'students_not_continuing': not_continuing,
            'students_not_sure': not_sure,
            'pct_continuing': pct_continuing,
            'pct_not_continuing': pct_not_continuing,
            'pct_not_sure': pct_not_sure
        }


class DatasetSeparationModel:
    """
    Manages automatic dataset separation from the master MySQL database.
    Generates 4 separated datasets:
    1. all_students.csv (ALL registered students)
    2. continue_students.csv (YES decision)
    3. not_continue_students.csv (NO decision + aggregated selected reasons)
    4. not_sure_students.csv (NOT SURE decision)
    """

    @staticmethod
    def export_separated_datasets():
        """Query MySQL and regenerate all 4 CSV datasets automatically."""
        dataset_dir = Config.BASE_DIR / 'dataset'
        exports_dir = Config.BASE_DIR / 'exports'
        dataset_dir.mkdir(parents=True, exist_ok=True)
        exports_dir.mkdir(parents=True, exist_ok=True)

        # 1. Fetch all students
        all_students = fetch_all("SELECT * FROM all_students ORDER BY created_at DESC")
        
        # 2. Fetch reasons mapped by student_id
        reasons_rows = fetch_all("SELECT student_id, category, reason FROM student_not_continue_reasons ORDER BY student_id")
        reasons_map = {}
        for r in reasons_rows:
            sid = r['student_id']
            if sid not in reasons_map:
                reasons_map[sid] = []
            reasons_map[sid].append(f"[{r['category']}] {r['reason']}")

        # Prepare fieldnames
        if all_students:
            fieldnames = list(all_students[0].keys())
        else:
            fieldnames = [
                'student_id', 'student_name', 'age', 'gender', 'email', 'mobile_number',
                'address', 'district', 'state', 'current_qualification', 'college_name',
                'graduation_year', 'higher_education_decision', 'pref_course', 'pref_degree',
                'pref_college_type', 'pref_study_mode', 'pref_location', 'funding_source',
                'admission_status', 'expected_admission_year', 'continue_reason',
                'financial_problems_affecting', 'need_to_work_for_family', 'interested_if_financial_aid',
                'would_continue_if_scholarship', 'support_encouraging_continuation', 'additional_comments',
                'not_sure_uncertainty_reasons', 'not_sure_financial_difficulties', 'not_sure_career_guidance',
                'not_sure_interest_with_support', 'not_sure_encouraging_factors', 'created_at', 'updated_at'
            ]

        # Dataset 1: all_students.csv
        file_all = dataset_dir / 'all_students.csv'
        with open(file_all, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in all_students:
                writer.writerow(row)

        # Dataset 2: continue_students.csv
        continue_students = [r for r in all_students if r.get('higher_education_decision') == 'Yes']
        continue_fields = [
            'student_id', 'student_name', 'gender', 'email', 'mobile_number', 'district', 'state',
            'current_qualification', 'college_name', 'graduation_year', 'pref_course', 'pref_degree',
            'pref_college_type', 'pref_study_mode', 'pref_location', 'funding_source', 'admission_status',
            'expected_admission_year', 'continue_reason', 'created_at'
        ]
        file_continue = dataset_dir / 'continue_students.csv'
        with open(file_continue, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=continue_fields)
            writer.writeheader()
            for r in continue_students:
                filtered_row = {k: r.get(k, '') for k in continue_fields}
                writer.writerow(filtered_row)

        # Dataset 3: not_continue_students.csv (Includes combined reasons)
        not_continue_students = [r for r in all_students if r.get('higher_education_decision') == 'No']
        not_continue_fields = [
            'student_id', 'student_name', 'gender', 'email', 'mobile_number', 'district', 'state',
            'current_qualification', 'college_name', 'graduation_year', 'selected_reasons',
            'financial_problems_affecting', 'need_to_work_for_family', 'interested_if_financial_aid',
            'would_continue_if_scholarship', 'support_encouraging_continuation', 'additional_comments', 'created_at'
        ]
        file_not_continue = dataset_dir / 'not_continue_students.csv'
        with open(file_not_continue, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=not_continue_fields)
            writer.writeheader()
            for r in not_continue_students:
                filtered_row = {k: r.get(k, '') for k in not_continue_fields if k != 'selected_reasons'}
                filtered_row['selected_reasons'] = " | ".join(reasons_map.get(r['student_id'], []))
                writer.writerow(filtered_row)

        # Dataset 4: not_sure_students.csv
        not_sure_students = [r for r in all_students if r.get('higher_education_decision') == 'Not Sure']
        not_sure_fields = [
            'student_id', 'student_name', 'gender', 'email', 'mobile_number', 'district', 'state',
            'current_qualification', 'college_name', 'graduation_year', 'not_sure_uncertainty_reasons',
            'not_sure_financial_difficulties', 'not_sure_career_guidance', 'not_sure_interest_with_support',
            'not_sure_encouraging_factors', 'created_at'
        ]
        file_not_sure = dataset_dir / 'not_sure_students.csv'
        with open(file_not_sure, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=not_sure_fields)
            writer.writeheader()
            for r in not_sure_students:
                filtered_row = {k: r.get(k, '') for k in not_sure_fields}
                writer.writerow(filtered_row)

        logger.info(
            f"Datasets refreshed: All={len(all_students)}, Continue={len(continue_students)}, "
            f"NotContinue={len(not_continue_students)}, NotSure={len(not_sure_students)}"
        )
        return {
            'all_count': len(all_students),
            'continue_count': len(continue_students),
            'not_continue_count': len(not_continue_students),
            'not_sure_count': len(not_sure_students)
        }


class AdminModel:
    @staticmethod
    def ensure_default_admin():
        """Ensure default administrator exists with secure password hash."""
        admin = fetch_one("SELECT * FROM admin_users WHERE username = %s", ('admin',))
        if not admin:
            pw_hash = generate_password_hash('admin123')
            execute_query(
                "INSERT INTO admin_users (username, password_hash, full_name, email, role) VALUES (%s, %s, %s, %s, %s)",
                ('admin', pw_hash, 'System Administrator', 'admin@education.ac.in', 'Administrator')
            )
            logger.info("Default administrator account created: admin / admin123")

    @staticmethod
    def verify_login(username, password):
        """Validate administrator credentials."""
        admin = fetch_one("SELECT * FROM admin_users WHERE username = %s", (username,))
        if admin and check_password_hash(admin['password_hash'], password):
            return admin
        return None
