import random
import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Ensure project root is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database.db_connection import init_db, get_db_connection, execute_query
from models.database_models import StudentModel, DatasetSeparationModel, AdminModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample Data Dictionaries for Realistic Indian Educational Context
FIRST_NAMES = [
    "Aarav", "Aditi", "Akhil", "Ananya", "Arjun", "Bhavya", "Chetan", "Deepa", "Darshan", "Divya",
    "Gaurav", "Harshitha", "Ishan", "Kavya", "Kiran", "Madhav", "Manish", "Meghana", "Nikhil", "Neha",
    "Pooja", "Pranav", "Rahul", "Rakshitha", "Rohit", "Sahana", "Sanjay", "Shreya", "Siddharth", "Sneha",
    "Suraj", "Swathi", "Tanvi", "Tejas", "Varun", "Vidyashree", "Vinay", "Vishal", "Yash", "Yuktha"
]

LAST_NAMES = [
    "Bhat", "Gowda", "Hegde", "Joshi", "Kumar", "Murthy", "Nayak", "Patil", "Prasad", "Rao",
    "Reddy", "Sharma", "Shetty", "Singh", "Verma", "Kulkarni", "Deshmukh", "Nair", "Pillai", "Iyer"
]

COLLEGES = [
    "Bangalore Institute of Technology, Bengaluru",
    "RV College of Engineering, Bengaluru",
    "BMS College of Engineering, Bengaluru",
    "PES University, Bengaluru",
    "MS Ramaiah Institute of Technology, Bengaluru",
    "National Institute of Technology Karnataka, Surathkal",
    "St. Joseph's University, Bengaluru",
    "Christ University, Bengaluru",
    "KLE Technological University, Hubballi",
    "SDM College of Technology, Ujire",
    "Government First Grade College, Mangaluru",
    "Government Science College, Hassan",
    "Sahyadri College of Engineering, Mangaluru",
    "University of Mysore PG Campus, Mysuru",
    "Karnatak Science College, Dharwad"
]

DISTRICTS = [
    "Bengaluru Urban", "Bengaluru Rural", "Mysuru", "Mangaluru (Dakshina Kannada)",
    "Udupi", "Hubballi-Dharwad", "Belagavi", "Tumakuru", "Shivamogga", "Hassan",
    "Davangere", "Ballari", "Kalaburagi", "Mandya", "Kolar"
]

QUALIFICATIONS = [
    "BCA (Bachelor of Computer Applications)",
    "B.Sc (Computer Science)",
    "B.Tech (Information Technology)",
    "B.Sc (Information Science)",
    "B.Sc (Electronics & Mathematics)",
    "B.Com (Computer Applications)",
    "BBA (Information Systems)"
]

CONTINUE_COURSES = [
    ("MCA (Master of Computer Applications)", "MCA"),
    ("MBA (Master of Business Administration)", "MBA"),
    ("M.Sc (Computer Science)", "MSc"),
    ("M.Sc (Data Science & AI)", "MSc"),
    ("M.Com (Finance & Analytics)", "MCom"),
    ("M.Tech (Software Engineering)", "Other"),
    ("M.Sc (Cyber Security)", "MSc")
]

CONTINUE_REASONS = [
    "To specialize in Artificial Intelligence and Machine Learning for top tech roles.",
    "Higher education is required to qualify for senior software engineering and leadership positions.",
    "Aiming for campus placement in Tier-1 product-based companies offering higher CTC.",
    "Interested in academic research, PhD pathways, and university lecturing.",
    "To transition into cloud architecture and enterprise cybersecurity.",
    "Personal passion for computer science and expanding advanced domain knowledge."
]

NOT_CONTINUE_REASONS_CATALOG = {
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
        "Lack of awareness about higher education",
        "Exploring overseas working visa"
    ]
}

NOT_SURE_UNCERTAINTIES = [
    "Confused between taking up an entry-level job immediately or preparing for national MCA entrance exams.",
    "Awaiting undergraduate final semester results and entrance exam cutoffs before making a final commitment.",
    "Uncertain whether investing in a 2-year Master's degree will guarantee a better return on investment than job experience.",
    "Evaluating family financial stability and feasibility of education loans.",
    "Lack of personalized career counselling regarding specialization demand in the IT industry."
]

def seed_database(num_records=160):
    """Seed the database with diverse, realistic student survey records."""
    print("Step 1: Initializing database schema...")
    init_db()

    print("Step 2: Ensuring default admin user exists...")
    AdminModel.ensure_default_admin()

    # Clear existing students to ensure a fresh, consistent seed
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SET FOREIGN_KEY_CHECKS = 0;")
            cur.execute("TRUNCATE TABLE student_counselling_records;")
            cur.execute("TRUNCATE TABLE student_not_continue_reasons;")
            cur.execute("TRUNCATE TABLE all_students;")
            cur.execute("SET FOREIGN_KEY_CHECKS = 1;")
        conn.commit()
    finally:
        conn.close()

    print(f"Step 3: Generating {num_records} realistic student records...")
    random.seed(42)
    start_date = datetime.now() - timedelta(days=90)

    for i in range(1, num_records + 1):
        student_id = f"STU2026{i:04d}"
        gender = random.choice(["Male", "Female"])
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        full_name = f"{first_name} {last_name}"
        email = f"{first_name.lower()}.{last_name.lower()}{i}@example.edu.in"
        mobile = f"+91 {random.choice([7, 8, 9])}{random.randint(100000000, 999999999)}"
        district = random.choice(DISTRICTS)
        qualification = random.choice(QUALIFICATIONS)
        college = random.choice(COLLEGES)
        grad_year = random.choice([2025, 2026, 2026])
        age = random.randint(20, 24)
        address = f"#{random.randint(10, 890)}, Main Road, {district}, Karnataka"

        # Decisions: 55% Yes, 30% No, 15% Not Sure
        roll = random.random()
        if roll < 0.55:
            decision = "Yes"
        elif roll < 0.85:
            decision = "No"
        else:
            decision = "Not Sure"

        record = {
            'student_id': student_id,
            'student_name': full_name,
            'age': age,
            'gender': gender,
            'email': email,
            'mobile_number': mobile,
            'address': address,
            'district': district,
            'state': "Karnataka",
            'current_qualification': qualification,
            'college_name': college,
            'graduation_year': grad_year,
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

        if decision == "Yes":
            course, degree = random.choice(CONTINUE_COURSES)
            record.update({
                'pref_course': course,
                'pref_degree': degree,
                'pref_college_type': random.choice(["Government", "Private", "Government"]),
                'pref_study_mode': random.choice(["Regular", "Regular", "Distance", "Online"]),
                'pref_location': random.choice(["Same City", "Other City", "Abroad", "Same City"]),
                'funding_source': random.choice(["Family", "Scholarship", "Education Loan", "Self-funded"]),
                'admission_status': random.choice(["Not Applied", "Applied", "Admitted"]),
                'expected_admission_year': random.choice([2026, 2027]),
                'continue_reason': random.choice(CONTINUE_REASONS)
            })

        elif decision == "No":
            # Pick 2 to 4 categorized reasons
            chosen_cats = random.sample(list(NOT_CONTINUE_REASONS_CATALOG.keys()), k=random.randint(2, 4))
            for cat in chosen_cats:
                reason_text = random.choice(NOT_CONTINUE_REASONS_CATALOG[cat])
                reasons_list.append({'category': cat, 'reason': reason_text})

            has_fin = any(r['category'] == 'Financial' for r in reasons_list)
            record.update({
                'financial_problems_affecting': "Yes" if has_fin else random.choice(["Yes", "No"]),
                'need_to_work_for_family': random.choice(["Yes", "No"]),
                'interested_if_financial_aid': random.choice(["Yes", "Maybe", "No"]),
                'would_continue_if_scholarship': random.choice(["Yes", "Yes", "Maybe", "No"]),
                'support_encouraging_continuation': random.choice([
                    "100% tuition scholarship and monthly hostel stipend",
                    "Flexible evening classes or distance education with recognized degree",
                    "Guidance on low-interest education loans and fee installments",
                    "Placement guarantee and skill coaching programs"
                ]),
                'additional_comments': "Hoping for government scholarship notifications and flexible PG programs."
            })

        else:  # Not Sure
            record.update({
                'not_sure_uncertainty_reasons': random.choice(NOT_SURE_UNCERTAINTIES),
                'not_sure_financial_difficulties': random.choice(["Yes", "No"]),
                'not_sure_career_guidance': random.choice(["Yes", "No"]),
                'not_sure_interest_with_support': random.choice(["Yes", "Maybe"]),
                'not_sure_encouraging_factors': random.choice([
                    "Clarity on postgraduate placement statistics and average packages",
                    "Financial sponsorship or institutional scholarship schemes",
                    "Access to professional faculty counselling"
                ])
            })

        # Insert directly
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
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
                    not_sure_interest_with_support, not_sure_encouraging_factors, created_at
                ) VALUES (
                    %(student_id)s, %(student_name)s, %(age)s, %(gender)s, %(email)s, %(mobile_number)s,
                    %(address)s, %(district)s, %(state)s, %(current_qualification)s, %(college_name)s,
                    %(graduation_year)s, %(higher_education_decision)s,
                    %(pref_course)s, %(pref_degree)s, %(pref_college_type)s, %(pref_study_mode)s,
                    %(pref_location)s, %(funding_source)s, %(admission_status)s, %(expected_admission_year)s, %(continue_reason)s,
                    %(financial_problems_affecting)s, %(need_to_work_for_family)s, %(interested_if_financial_aid)s,
                    %(would_continue_if_scholarship)s, %(support_encouraging_continuation)s, %(additional_comments)s,
                    %(not_sure_uncertainty_reasons)s, %(not_sure_financial_difficulties)s, %(not_sure_career_guidance)s,
                    %(not_sure_interest_with_support)s, %(not_sure_encouraging_factors)s, %(created_at)s
                )
                """
                row_date = start_date + timedelta(days=int(i * 0.5), hours=random.randint(0, 12))
                record['created_at'] = row_date
                cur.execute(sql_master, record)

                if decision == "No" and reasons_list:
                    sql_reason = "INSERT INTO student_not_continue_reasons (student_id, category, reason) VALUES (%s, %s, %s)"
                    cur.executemany(sql_reason, [(student_id, r['category'], r['reason']) for r in reasons_list])
            conn.commit()
        finally:
            conn.close()

    print("Step 4: Executing automatic dataset separation...")
    counts = DatasetSeparationModel.export_separated_datasets()
    print(f"Dataset Separation Complete: {counts}")
    print("Database seeding successfully finished!")

if __name__ == '__main__':
    seed_database()
