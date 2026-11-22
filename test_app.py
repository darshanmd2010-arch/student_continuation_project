"""
Comprehensive Automated Test Suite for AI-Based Higher Education Advisory System
Executes tests across all modules: Database, Models, Datasets, ML, Routes, Counselling, and Reports.
"""

import sys
import os
import unittest
from pathlib import Path

# Ensure project root is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app import create_app
from config import Config
from database.db_connection import get_db_connection, fetch_all, fetch_one
from models.database_models import StudentModel, DatasetSeparationModel, AdminModel
from ml.predict import HistoricalModelPredictor
from modules.counselling import generate_student_counselling
from modules.reports_generator import generate_student_pdf_report
from modules.data_analysis import get_survey_analysis, get_chart_data

class HigherEducationSystemTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Set up Flask test client and ensure system readiness."""
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()

    def test_01_database_connectivity_and_schema(self):
        """Test MySQL connection and verify required master and relational tables exist."""
        conn = get_db_connection()
        self.assertIsNotNone(conn)
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES;")
            tables = [t[f"Tables_in_{Config.DB_NAME}"] for t in cur.fetchall()]
        conn.close()

        required_tables = [
            'all_students', 'student_not_continue_reasons',
            'student_counselling_records', 'admin_users', 'ml_predictions'
        ]
        for tbl in required_tables:
            self.assertIn(tbl, tables, f"Required table '{tbl}' missing from MySQL!")

    def test_02_default_admin_user(self):
        """Verify default admin user credentials and password hash authentication."""
        AdminModel.ensure_default_admin()
        admin = AdminModel.verify_login('admin', 'admin123')
        self.assertIsNotNone(admin, "Admin login verification failed for admin / admin123")
        self.assertEqual(admin['username'], 'admin')

        # Invalid password check
        bad_admin = AdminModel.verify_login('admin', 'wrongpass')
        self.assertIsNone(bad_admin)

    def test_03_student_registration_and_master_db(self):
        """Test registration of a student with 'No' decision and categorized reasons."""
        test_id = "STU_TEST_001"
        student_data = {
            'student_id': test_id,
            'student_name': "Unit Test Student",
            'age': 22,
            'gender': "Female",
            'email': "unittest@test.edu.in",
            'mobile_number': "+91 9999900000",
            'address': "Test Address, Bengaluru",
            'district': "Bengaluru Urban",
            'state': "Karnataka",
            'current_qualification': "BCA (Bachelor of Computer Applications)",
            'college_name': "Test College of Computer Science",
            'graduation_year': 2026,
            'higher_education_decision': "No",
            'pref_course': None,
            'pref_degree': None,
            'pref_college_type': None,
            'pref_study_mode': None,
            'pref_location': None,
            'funding_source': None,
            'admission_status': None,
            'expected_admission_year': None,
            'continue_reason': None,
            'financial_problems_affecting': "Yes",
            'need_to_work_for_family': "Yes",
            'interested_if_financial_aid': "Yes",
            'would_continue_if_scholarship': "Yes",
            'support_encouraging_continuation': "Full tuition scholarship",
            'additional_comments': "Unit test record",
            'not_sure_uncertainty_reasons': None,
            'not_sure_financial_difficulties': None,
            'not_sure_career_guidance': None,
            'not_sure_interest_with_support': None,
            'not_sure_encouraging_factors': None
        }
        reasons_list = [
            {'category': 'Financial', 'reason': 'High college fees'},
            {'category': 'Financial', 'reason': 'Family income is low'},
            {'category': 'Family', 'reason': 'Need to support family financially'}
        ]

        # Delete existing test record if present
        StudentModel.delete_student(test_id)

        # Register
        saved_id = StudentModel.register_student(student_data, reasons_list)
        self.assertEqual(saved_id, test_id)

        # Retrieve and verify
        retrieved = StudentModel.get_student_by_id(test_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved['student_name'], "Unit Test Student")
        self.assertEqual(retrieved['higher_education_decision'], "No")
        self.assertEqual(len(retrieved['reasons']), 3)

        # Clean up test student
        StudentModel.delete_student(test_id)

    def test_04_automatic_dataset_separation(self):
        """Test dataset separation export of the 4 required CSV files."""
        counts = DatasetSeparationModel.export_separated_datasets()
        self.assertGreater(counts['all_count'], 0)
        self.assertGreater(counts['continue_count'], 0)
        self.assertGreater(counts['not_continue_count'], 0)
        self.assertGreater(counts['not_sure_count'], 0)

        # Check physical CSV files
        self.assertTrue(Config.ALL_STUDENTS_CSV.exists())
        self.assertTrue(Config.CONTINUE_STUDENTS_CSV.exists())
        self.assertTrue(Config.NOT_CONTINUE_STUDENTS_CSV.exists())
        self.assertTrue(Config.NOT_SURE_STUDENTS_CSV.exists())

    def test_05_machine_learning_prediction(self):
        """Test ML prediction on the 27 historical attributes."""
        sample_input = {
            "Marital status": 1,
            "Application mode": 1,
            "Application order": 1,
            "Course": 9500,
            "Daytime/evening attendance": 1,
            "Previous qualification": 1,
            "Nationality": 1,
            "Mother's qualification": 1,
            "Father's qualification": 1,
            "Mother's occupation": 3,
            "Father's occupation": 3,
            "Displaced": 1,
            "Educational special needs": 0,
            "Debtor": 0,
            "Tuition fees up to date": 1,
            "Gender": 0,
            "Scholarship holder": 1,
            "Age at enrollment": 19,
            "International": 0,
            "Curricular units credited": 0,
            "Curricular units enrolled": 12,
            "Curricular units evaluations": 14,
            "Curricular units approved": 12,
            "Curricular units grade": 15.8,
            "Unemployment rate": 10.8,
            "Inflation rate": 1.4,
            "GDP": 1.74
        }
        pred = HistoricalModelPredictor.predict(sample_input, student_ref="Test Eval", log_to_db=False)
        self.assertIn(pred['predicted_outcome'], ['Graduate', 'Dropout', 'Enrolled'])
        self.assertIn(pred['risk_level'], ['Low Risk', 'Moderate Risk', 'High Risk'])
        self.assertGreater(pred['confidence_score'], 0)
        self.assertIn('Graduate', pred['probabilities'])
        self.assertIn('Dropout', pred['probabilities'])
        self.assertIn('Enrolled', pred['probabilities'])

    def test_06_counselling_engine(self):
        """Test AI counselling generation for financial and academic barriers."""
        student_data = {
            'student_id': 'TEST_COUNSEL_1',
            'student_name': 'Kavya Rao',
            'higher_education_decision': 'No',
            'current_qualification': 'BCA',
            'financial_problems_affecting': 'Yes',
            'need_to_work_for_family': 'Yes'
        }
        reasons = [
            {'category': 'Financial', 'reason': 'High college fees'},
            {'category': 'Family', 'reason': 'Need to support family financially'}
        ]
        counsel = generate_student_counselling(student_data, reasons)
        self.assertIsNotNone(counsel['personalized_text'])
        self.assertGreater(len(counsel['recommendations']), 0)
        self.assertGreater(len(counsel['scholarships']), 0)
        self.assertGreater(len(counsel['action_items']), 0)

    def test_07_pdf_report_generation(self):
        """Test PDF dossier compilation via ReportLab."""
        student_data = {
            'student_id': 'PDF_TEST_101',
            'student_name': 'Deepa Hegde',
            'higher_education_decision': 'Yes',
            'current_qualification': 'B.Sc (Computer Science)',
            'college_name': 'Canara College, Mangaluru',
            'district': 'Mangaluru',
            'state': 'Karnataka',
            'graduation_year': 2026,
            'pref_degree': 'MCA',
            'pref_course': 'Master of Computer Applications',
            'pref_college_type': 'Government',
            'pref_study_mode': 'Regular',
            'funding_source': 'Scholarship',
            'expected_admission_year': 2026
        }
        counsel = generate_student_counselling(student_data, [])
        pdf_bytes = generate_student_pdf_report(student_data, counsel)
        self.assertTrue(len(pdf_bytes) > 1000, "PDF generation produced empty or truncated output!")
        self.assertTrue(pdf_bytes.startswith(b'%PDF'), "Output is not a valid PDF binary!")

    def test_08_public_and_admin_routes(self):
        """Test HTTP responses across all core routes."""
        # Home
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'AI-Based Higher Education Continuation', res.data)

        # Student Registration Form
        res = self.client.get('/student/register')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Higher Education Decision', res.data)

        # Admin Login
        res = self.client.get('/admin/login')
        self.assertEqual(res.status_code, 200)

        # Protected route without login (should redirect to login)
        res = self.client.get('/admin/dashboard', follow_redirects=False)
        self.assertEqual(res.status_code, 302)

        # Log in admin
        with self.client.session_transaction() as sess:
            sess['admin_logged_in'] = True
            sess['admin_user'] = 'admin'
            sess['admin_name'] = 'System Administrator'

        # Admin Dashboard
        res = self.client.get('/admin/dashboard')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Executive Analytics Dashboard', res.data)

        # Prediction Page
        res = self.client.get('/prediction')
        self.assertEqual(res.status_code, 200)

        # Analytics Page
        res = self.client.get('/analytics')
        self.assertEqual(res.status_code, 200)

        # Analytics Charts API
        res = self.client.get('/analytics/api/charts')
        self.assertEqual(res.status_code, 200)
        self.assertIn('chart1_decision', res.json)

        # Counselling Page
        res = self.client.get('/counselling')
        self.assertEqual(res.status_code, 200)

        # Reports Page
        res = self.client.get('/admin/reports')
        self.assertEqual(res.status_code, 200)

    def test_09_strict_problem_matching(self):
        """Verify that a student who chooses ONLY financial problems gets ONLY financial solutions."""
        student_data = {
            'student_id': 'FIN_ONLY_STU',
            'student_name': 'Ramesh Kumar',
            'higher_education_decision': 'No',
            'current_qualification': 'BCA'
        }
        # Student chooses ONLY Financial reasons
        reasons = [
            {'category': 'Financial', 'reason': 'High college fees'},
            {'category': 'Financial', 'reason': 'Family income is low'}
        ]
        counsel = generate_student_counselling(student_data, reasons)

        # Must have financial recommendations
        self.assertGreater(len(counsel['recommendations']), 0)
        self.assertGreater(len(counsel['scholarships']), 0)

        # Must NOT contain travel, hostel, exams, remedial classes, or distance education
        rec_titles = [r['title'].lower() for r in counsel['recommendations']]
        rec_details = [r['details'].lower() for r in counsel['recommendations']]
        all_text = " ".join(rec_titles + rec_details + [counsel['personalized_text'].lower()])

        self.assertNotIn("hostel", all_text)
        self.assertNotIn("transport pass", all_text)
        self.assertNotIn("remedial", all_text)
        self.assertNotIn("distance education", all_text)
        self.assertNotIn("evening college", all_text)

        # Should strictly contain scholarship, loan, or fee solutions
        self.assertTrue(any("scholarship" in t for t in rec_titles))
        self.assertTrue(any("loan" in t for t in rec_titles))

    def test_10_no_financial_problem_exclusion(self):
        """Verify that when a student chooses 'I don't have financial problems', NO financial solutions are given."""
        student_data = {
            'student_id': 'NO_FIN_STU',
            'student_name': 'Meera Shenoy',
            'higher_education_decision': 'No',
            'current_qualification': 'B.Sc (Computer Science)',
            'no_problem_financial': 'yes',
            'financial_problems_affecting': 'No',
            'need_to_work_for_family': 'No'
        }
        # Student chooses Academic and Employment reasons, but NO financial problem
        reasons = [
            {'category': 'Academic', 'reason': 'Poor academic performance'},
            {'category': 'Employment', 'reason': 'Want to get a job'}
        ]
        counsel = generate_student_counselling(student_data, reasons)

        # Scholarships catalog MUST be empty
        self.assertEqual(len(counsel['scholarships']), 0, "Scholarships catalog must be empty when student has no financial problem!")

        # Recommendations MUST NOT contain any financial advice
        rec_titles = [r['title'].lower() for r in counsel['recommendations']]
        rec_details = [r['details'].lower() for r in counsel['recommendations']]
        all_text = " ".join(rec_titles + rec_details + [counsel['personalized_text'].lower()])

        self.assertNotIn("scholarship", all_text, "Financial scholarship solution must not be given!")
        self.assertNotIn("education loan", all_text, "Education loan solution must not be given!")
        self.assertNotIn("vidya lakshmi", all_text, "Vidya Lakshmi must not be given!")
        self.assertNotIn("fee concession", all_text, "Fee concession must not be given!")

        # Must contain Academic and Employment solutions
        self.assertTrue(any("remedial" in t or "mentoring" in t for t in rec_titles))
        self.assertTrue(any("evening" in t or "work-study" in t or "wilp" in t for t in rec_titles))

if __name__ == '__main__':
    unittest.main()
