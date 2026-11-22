# AI-Based Higher Education Continuation Prediction and Student Counselling System Using Machine Learning

**Academic Project (MCA Final Year Project - 2026)**  
**Technologies:** Python, Flask, MySQL, Machine Learning (Scikit-Learn, Joblib), HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js, ReportLab

---

## 1. Project Overview

The **AI-Based Higher Education Continuation Prediction and Student Counselling System** is a full-stack, enterprise-grade academic decision-support application developed as an MCA final-year project. 

The primary objective is to:
1. Collect authentic student academic and socioeconomic information through a dynamic survey interface.
2. Identify whether undergraduate students intend to continue into postgraduate higher education (e.g., MCA, MBA, M.Sc).
3. Identify the underlying multidimensional reasons when students do not intend to continue (Financial, Family, Academic, Employment, Personal, Institutional, Accessibility).
4. Store all student records in ONE common master MySQL table (`all_students`) and automatically generate separated CSV datasets (`all_students.csv`, `continue_students.csv`, `not_continue_students.csv`, `not_sure_students.csv`).
5. Predict student educational outcomes (`Graduate`, `Dropout`, `Enrolled`) using a machine learning pipeline trained on 27 historical educational attributes.
6. Deliver evidence-based, transparent, rule-grounded personalized counselling recommendations, scholarship schemes, and downloadable PDF dossiers.

---

## 2. Technology Stack

- **Backend:** Python (v3.10+ / v3.12), Flask (v3.1.3), Werkzeug Security
- **Frontend:** HTML5, CSS3, JavaScript (ES6), Bootstrap 5 (v5.3.3), Bootstrap Icons (v1.11.3)
- **Database:** MySQL Server 8.0 with InnoDB relational engine, Foreign Key Cascades, Parameterized SQL
- **Machine Learning:** Pandas, NumPy, Scikit-Learn (Random Forest, Decision Tree, Logistic Regression)
- **Model Persistence:** Joblib (`saved_models/student_model.joblib`)
- **Data Visualizations:** Chart.js (v4.4.2), Matplotlib (v3.11), Seaborn
- **Dossier & Document Export:** ReportLab (v5.1) for PDF reports, CSV export module

---

## 3. Main Project Modules

The application is structured into 11 fully functional modules:

1. **Home Page (`/`):** Professional landing page featuring project objectives, workflow steps, live MySQL summary counters, student registration shortcut, and admin authentication link.
2. **Student Registration and Data Collection (`/student/register`):** Collects basic student details (ID, Name, Age, Gender, Contact, Location, College, Qualification, Graduation Year).
3. **Dynamic Student Information Form:** JavaScript-driven conditional branching based on the continuation decision:
   - **Yes, I want to continue:** Preferred degree (MCA, MBA, MSc, etc.), course, college type, study mode, location, funding, and career motivation.
   - **No, I don't want to continue:** Categorized multi-select reasons (Financial, Family, Academic, Employment, Personal, Institutional, Accessibility, Other) and 6 diagnostic questions.
   - **I am not sure:** Uncertainty reasons, financial challenges, career guidance availability, and encouraging factors.
4. **Student Database Management:** Unified persistence in MySQL master table `all_students` with child relational tables.
5. **Automatic Dataset Separation:** Automatically extracts and regenerates 4 separated CSV datasets upon any student insert, update, or deletion.
6. **Machine Learning Prediction (`/prediction`):** Predicts `Graduate`, `Dropout`, or `Enrolled` using 27 historical academic attributes with probability distributions, risk category, and explainable feature importances.
7. **Data Analysis (`/analytics`):** Real-time aggregation of continuation percentages, top dropout barriers, financial hardship rates, and scholarship willingness.
8. **Data Visualization Dashboard (`/analytics` & `/analytics/api/charts`):** 9 interactive Chart.js graphs fed dynamically by MySQL API endpoints.
9. **AI-Based Student Counselling (`/counselling`):** Transparent rule-grounded recommendations, central/state scholarship schemes (NSP, Post-Matric, Vidya Lakshmi), distance/online degrees (IGNOU/KSOU), and remedial academic clinics.
10. **Reports and Dataset Export (`/admin/reports`):** Download links for all 4 separated CSV datasets and individual student PDF dossiers.
11. **Admin Login and Management (`/admin/dashboard` & `/admin/students`):** Secure session-protected admin portal with sorting, filtering, pagination, and student profile views.

---

## 4. Database Schema & Architecture

The database architecture ensures relational integrity and parameterized SQL execution:

```
                          ┌───────────────────────────┐
                          │   Master Table:           │
                          │   all_students            │
                          │  (student_id = PK)        │
                          └─────────────┬─────────────┘
                                        │
                 ┌──────────────────────┼──────────────────────┐
                 │ 1:N Cascade          │ 1:N Cascade          │
                 ▼                      ▼                      ▼
┌─────────────────────────────┐ ┌─────────────────────────────┐ ┌─────────────────────────────┐
│ student_not_continue_reasons│ │ student_counselling_records │ │      ml_predictions         │
│ (Financial, Family, etc.)   │ │ (Recommendations & Guidance)│ │ (Historical Prediction Logs)│
└─────────────────────────────┘ └─────────────────────────────┘ └─────────────────────────────┘
```

### Master Table: `all_students`
Stores every registered student with their basic information, decision, and decision-specific responses.

### Automatic Dataset Separation
Whenever student data changes, the system exports 4 distinct CSV files from MySQL:
1. `dataset/all_students.csv`: Contains ALL registered student records.
2. `dataset/continue_students.csv`: Contains only students who selected `Yes`.
3. `dataset/not_continue_students.csv`: Contains only students who selected `No`, with aggregated reasons.
4. `dataset/not_sure_students.csv`: Contains only students who selected `Not Sure`.

---

## 5. Machine Learning Pipeline & Benchmark

The system integrates a classification pipeline trained on historical university records (4,424 samples) across 27 attributes:
- **Demographic:** Marital status, Gender, Age at enrollment, Displaced, Nationality, International.
- **Socioeconomic:** Tuition fees up to date, Debtor, Scholarship holder, Parents' qualification & occupation.
- **Academic:** Curricular units credited, enrolled, evaluations, approved, curricular grade.
- **Economic Indicators:** Unemployment rate, Inflation rate, GDP.

### Model Evaluation Benchmark (Stratified 80/20 Split)
| Algorithm | Accuracy | Weighted Precision | Weighted Recall | Weighted F1-Score | Status |
|---|---|---|---|---|---|
| **Random Forest Classifier** | **78.19%** | **76.84%** | **78.19%** | **76.65%** | **Selected Best Model** |
| **Decision Tree Classifier** | 75.71% | 74.02% | 75.71% | 73.79% | Candidate |
| **Logistic Regression** | 71.30% | 67.24% | 71.30% | 68.15% | Baseline |

The best model and its preprocessing pipeline are serialized to `saved_models/student_model.joblib`.

---

## 6. Project Directory Structure

```
student_continuation_project/
│
├── app.py                      # Main Flask application and blueprint registration
├── config.py                   # Centralized MySQL credentials and file paths
├── requirements.txt            # Python dependencies
├── README.md                   # Complete academic documentation
├── test_app.py                 # Automated test suite (8 comprehensive test cases)
│
├── database/
│   ├── db_connection.py        # MySQL connection pooling and query helpers
│   ├── schema.sql              # Database DDL schema (all_students, reasons, admin, etc.)
│   └── seed_data.py            # High-performance batch data seeder & dataset separator
│
├── models/
│   └── database_models.py      # Data access layer, dataset separation, and admin auth
│
├── routes/
│   ├── home.py                 # Landing page route
│   ├── student.py              # Dynamic student registration & survey routes
│   ├── admin.py                # Admin authentication, dashboard, directory & exports
│   ├── prediction.py           # ML historical outcome prediction route & presets
│   ├── analytics.py            # Data analytics & Chart.js API endpoint
│   └── counselling.py          # AI-based student counselling & PDF download
│
├── ml/
│   ├── train_model.py          # ML pipeline training, comparative evaluation & plots
│   ├── predict.py              # Single/batch inference and risk categorization
│   ├── preprocess.py           # Feature transformer and scaling pipeline
│   ├── evaluate.py             # Metrics calculation and Matplotlib chart generator
│   └── feature_importance.py   # Top predictive factor explainability
│
├── saved_models/
│   ├── student_model.joblib    # Serialized scikit-learn pipeline
│   └── model_metrics.json      # Evaluation metrics and confusion matrices
│
├── dataset/
│   ├── historical_student_data.csv # 4,424 historical records with 27 attributes
│   ├── all_students.csv        # Auto-separated dataset 1: All registered students
│   ├── continue_students.csv   # Auto-separated dataset 2: Continuing students
│   ├── not_continue_students.csv # Auto-separated dataset 3: Non-continuing students
│   └── not_sure_students.csv   # Auto-separated dataset 4: Undecided students
│
├── exports/                    # On-demand student export directory
│
├── modules/
│   ├── counselling.py          # AI and rule-grounded counselling recommendation engine
│   ├── data_analysis.py        # Survey aggregation and Chart.js payload builder
│   └── reports_generator.py    # ReportLab PDF dossier generator
│
├── templates/
│   ├── base.html               # Master layout with responsive navbar & footer
│   ├── index.html              # Modern landing page
│   ├── student_form.html       # Dynamic registration form (Yes, No, Not Sure branches)
│   ├── student_success.html    # Confirmation and instant counselling preview
│   ├── admin_login.html        # Admin sign-in interface
│   ├── dashboard.html          # Executive summary dashboard with 6 KPI cards
│   ├── students.html           # Full student directory with search, filter & pagination
│   ├── student_detail.html     # Comprehensive student dossier
│   ├── prediction.html         # ML prediction interface with preset selector
│   ├── analytics.html          # 9 Chart.js visualizations and survey analytics
│   ├── counselling.html        # Interactive counselling advisor with scholarship portal
│   ├── print_counselling.html  # Official printable counselling letter
│   ├── reports.html            # Dataset download and PDF generation hub
│   ├── 404.html                # Friendly 404 error page
│   └── 500.html                # Friendly 500 error page
│
└── static/
    ├── css/
    │   └── style.css           # Custom academic portal styling
    ├── js/
    │   └── main.js             # Dynamic form toggle, preset loader & Chart.js logic
    └── images/
        ├── confusion_matrix.png
        ├── model_comparison.png
        └── feature_importance.png
```

---

## 7. Installation & Setup Instructions

### Prerequisites
1. **Python 3.10+** (Tested on Python 3.12).
2. **MySQL Server 8.0** running on `localhost:3306`.

### Step 1: Navigate to Project Directory
```powershell
cd C:\Users\saiya\.gemini\antigravity\scratch\student_continuation_project
```

### Step 2: Create and Activate Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database
The application connects to MySQL via `config.py`. Ensure your MySQL credentials are configured:
- **Host:** `localhost`
- **Port:** `3306`
- **User:** `root`
- **Password:** `Darshu#123` *(or your local MySQL root password)*
- **Database:** `student_continuation_db`

### Step 5: Initialize Schema & Seed Authentic Survey Data
Run the seeding script to create all MySQL tables, insert the default admin user, populate 160 realistic student survey records, and auto-export the separated CSV files:
```powershell
python -m database.seed_data
```

### Step 6: Train Machine Learning Pipeline
Train and evaluate Random Forest, Decision Tree, and Logistic Regression models and serialize artifacts:
```powershell
python -m ml.train_model
```

### Step 7: Launch Web Application
```powershell
python app.py
```
Open your browser and navigate to:
```
http://localhost:5000
```

---

## 8. Default Administrator Credentials

- **Login URL:** `http://localhost:5000/admin/login`
- **Username:** `admin`
- **Password:** `admin123`

---

## 9. Verification & Automated Testing

To execute the automated test suite verifying database connectivity, dynamic forms, dataset separation, ML prediction, and PDF generation:
```powershell
python test_app.py
```
Expected output:
```
Ran 8 tests in 6.932s
OK
```
