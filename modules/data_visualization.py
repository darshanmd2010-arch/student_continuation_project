import logging
from database.db_connection import fetch_all, fetch_one

logger = logging.getLogger(__name__)

# Color Palette (Navy, Purple, Indigo, Emerald, Coral)
PALETTE = {
    'primary': '#1a237e',
    'secondary': '#5e35b1',
    'accent': '#00bcd4',
    'success': '#10b981',
    'danger': '#ef4444',
    'warning': '#f59e0b',
    'purple_light': '#7e57c2',
    'indigo_light': '#3949ab',
    'chart_colors': [
        '#1a237e', '#5e35b1', '#3949ab', '#7e57c2',
        '#00bcd4', '#10b981', '#f59e0b', '#ec4899', '#6366f1'
    ]
}

def get_continuation_pie_data():
    """1. Student continuation vs non-continuation pie chart data."""
    sql = """
        SELECT 
            Higher_Education_Continuation, 
            COUNT(*) AS count 
        FROM students 
        GROUP BY Higher_Education_Continuation;
    """
    rows = fetch_all(sql)
    labels = []
    data = []
    for r in rows:
        label = "Continue Master's" if str(r['Higher_Education_Continuation']).strip() == 'Yes' else "Not Continue Master's"
        labels.append(label)
        data.append(int(r['count']))

    return {
        'labels': labels,
        'datasets': [{
            'data': data,
            'backgroundColor': [PALETTE['success'], PALETTE['danger']],
            'hoverOffset': 6
        }]
    }

def get_gender_distribution_data():
    """2. Gender-wise student distribution and continuation breakdown."""
    sql = """
        SELECT 
            Gender,
            SUM(CASE WHEN Higher_Education_Continuation = 'Yes' THEN 1 ELSE 0 END) AS continuing,
            SUM(CASE WHEN Higher_Education_Continuation = 'No' THEN 1 ELSE 0 END) AS not_continuing,
            COUNT(*) as total
        FROM students
        GROUP BY Gender
        ORDER BY Gender ASC;
    """
    rows = fetch_all(sql)
    labels = [r['Gender'] for r in rows]
    cont = [int(r['continuing']) for r in rows]
    not_cont = [int(r['not_continuing']) for r in rows]

    return {
        'labels': labels,
        'datasets': [
            {
                'label': "Continuing Master's",
                'data': cont,
                'backgroundColor': PALETTE['primary']
            },
            {
                'label': "Not Continuing",
                'data': not_cont,
                'backgroundColor': PALETTE['purple_light']
            }
        ]
    }

def get_department_distribution_data():
    """3. Attribute-wise student distribution (Departments)."""
    sql = """
        SELECT Department, COUNT(*) AS count 
        FROM students 
        GROUP BY Department 
        ORDER BY count DESC;
    """
    rows = fetch_all(sql)
    return {
        'labels': [r['Department'] for r in rows],
        'datasets': [{
            'label': 'Total Students',
            'data': [int(r['count']) for r in rows],
            'backgroundColor': PALETTE['chart_colors'][:len(rows)]
        }]
    }

def get_continuation_by_department_data():
    """4. Continuation percentage across departments."""
    sql = """
        SELECT 
            Department,
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS cont_rate
        FROM students
        GROUP BY Department
        ORDER BY cont_rate DESC;
    """
    rows = fetch_all(sql)
    return {
        'labels': [r['Department'] for r in rows],
        'datasets': [{
            'label': 'Continuation Rate (%)',
            'data': [float(r['cont_rate']) for r in rows],
            'backgroundColor': PALETTE['secondary'],
            'borderColor': PALETTE['primary'],
            'borderWidth': 1
        }]
    }

def get_non_continuation_by_factors_data():
    """5. Non-continuation rate across critical risk factors (Fee, Debtor, Motivation, Failed Courses)."""
    sql = """
        SELECT 
            'Delayed Fees' AS factor,
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'No' AND Tuition_Fee_Status = 'Delayed' THEN 1 ELSE 0 END) * 100.0 / 
                  NULLIF(SUM(CASE WHEN Tuition_Fee_Status = 'Delayed' THEN 1 ELSE 0 END), 0), 1) AS non_cont_rate
        FROM students
        UNION ALL
        SELECT 
            'Debtor Status (Yes)',
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'No' AND Debtor_Status = 'Yes' THEN 1 ELSE 0 END) * 100.0 / 
                  NULLIF(SUM(CASE WHEN Debtor_Status = 'Yes' THEN 1 ELSE 0 END), 0), 1)
        FROM students
        UNION ALL
        SELECT 
            'Low Motivation',
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'No' AND Motivation = 'Low' THEN 1 ELSE 0 END) * 100.0 / 
                  NULLIF(SUM(CASE WHEN Motivation = 'Low' THEN 1 ELSE 0 END), 0), 1)
        FROM students
        UNION ALL
        SELECT 
            'Failed Courses > 0',
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'No' AND Number_of_Failed_Courses > 0 THEN 1 ELSE 0 END) * 100.0 / 
                  NULLIF(SUM(CASE WHEN Number_of_Failed_Courses > 0 THEN 1 ELSE 0 END), 0), 1)
        FROM students
        UNION ALL
        SELECT 
            'Low Engagement',
            ROUND(SUM(CASE WHEN Higher_Education_Continuation = 'No' AND Student_Engagement = 'Low' THEN 1 ELSE 0 END) * 100.0 / 
                  NULLIF(SUM(CASE WHEN Student_Engagement = 'Low' THEN 1 ELSE 0 END), 0), 1)
        FROM students;
    """
    rows = fetch_all(sql)
    return {
        'labels': [r['factor'] for r in rows],
        'datasets': [{
            'label': 'Discontinuation Risk Rate (%)',
            'data': [float(r['non_cont_rate'] or 0) for r in rows],
            'backgroundColor': PALETTE['danger']
        }]
    }

def get_academic_comparison_data():
    """6. Comparison of important academic attributes (GPA, Attendance, Exam Score)."""
    sql = """
        SELECT 
            Higher_Education_Continuation,
            ROUND(AVG(Cumulative_GPA), 2) AS avg_gpa,
            ROUND(AVG(Attendance_Percentage), 2) AS avg_attendance,
            ROUND(AVG(Entrance_Exam_Score), 2) AS avg_entrance,
            ROUND(AVG(Number_of_Failed_Courses), 2) AS avg_failed
        FROM students
        GROUP BY Higher_Education_Continuation;
    """
    rows = fetch_all(sql)
    cont_row = next((r for r in rows if r['Higher_Education_Continuation'] == 'Yes'), {})
    non_cont_row = next((r for r in rows if r['Higher_Education_Continuation'] == 'No'), {})

    labels = ['Average GPA (Scale 1-10)', 'Attendance %', 'Entrance Score %', 'Failed Courses (Avg)']
    cont_values = [
        float(cont_row.get('avg_gpa') or 0),
        float(cont_row.get('avg_attendance') or 0),
        float(cont_row.get('avg_entrance') or 0),
        float(cont_row.get('avg_failed') or 0) * 10 # scaled for chart visibility
    ]
    non_cont_values = [
        float(non_cont_row.get('avg_gpa') or 0),
        float(non_cont_row.get('avg_attendance') or 0),
        float(non_cont_row.get('avg_entrance') or 0),
        float(non_cont_row.get('avg_failed') or 0) * 10
    ]

    return {
        'labels': labels,
        'datasets': [
            {
                'label': "Continuing Students",
                'data': cont_values,
                'backgroundColor': PALETTE['primary']
            },
            {
                'label': "Non-Continuing Students",
                'data': non_cont_values,
                'backgroundColor': PALETTE['purple_light']
            }
        ]
    }
