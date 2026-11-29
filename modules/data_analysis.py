"""
Data Analysis & Visualization Module
Performs statistical aggregation across survey responses from the MySQL master database
and supplies real-time Chart.js JSON payloads.
"""

from database.db_connection import fetch_all, fetch_one

def get_survey_analysis():
    """
    Performs comprehensive statistical analysis across all survey dimensions
    directly using actual database records.
    """
    # 1. Decision Breakdown
    total_res = fetch_one("SELECT COUNT(*) AS total FROM all_students")
    total = total_res['total'] if total_res else 0

    yes_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'Yes'")
    continuing = yes_res['cnt'] if yes_res else 0

    no_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'No'")
    not_continuing = no_res['cnt'] if no_res else 0

    not_sure_res = fetch_one("SELECT COUNT(*) AS cnt FROM all_students WHERE higher_education_decision = 'Not Sure'")
    not_sure = not_sure_res['cnt'] if not_sure_res else 0

    pct_continuing = round((continuing / total * 100), 1) if total > 0 else 0.0
    pct_not_continuing = round((not_continuing / total * 100), 1) if total > 0 else 0.0
    pct_not_sure = round((not_sure / total * 100), 1) if total > 0 else 0.0

    # 2. Most Common Discontinuation Reasons (Overall Top 10)
    top_reasons = fetch_all("""
        SELECT reason, category, COUNT(*) AS count
        FROM student_not_continue_reasons
        GROUP BY reason, category
        ORDER BY count DESC
        LIMIT 10
    """)

    # 3. Categorized Reasons Breakdown
    category_counts = fetch_all("""
        SELECT category, COUNT(*) AS count
        FROM student_not_continue_reasons
        GROUP BY category
        ORDER BY count DESC
    """)

    # 4. Financial Difficulties Analysis
    financial_reasons = fetch_all("""
        SELECT reason, COUNT(*) AS count
        FROM student_not_continue_reasons
        WHERE category = 'Financial'
        GROUP BY reason
        ORDER BY count DESC
    """)
    
    fin_affected = fetch_one("""
        SELECT 
            SUM(CASE WHEN financial_problems_affecting = 'Yes' THEN 1 ELSE 0 END) AS yes_count,
            SUM(CASE WHEN financial_problems_affecting = 'No' THEN 1 ELSE 0 END) AS no_count
        FROM all_students WHERE higher_education_decision = 'No'
    """)

    # 5. Academic Reasons Analysis
    academic_reasons = fetch_all("""
        SELECT reason, COUNT(*) AS count
        FROM student_not_continue_reasons
        WHERE category = 'Academic'
        GROUP BY reason
        ORDER BY count DESC
    """)

    # 6. Family-Related Reasons
    family_reasons = fetch_all("""
        SELECT reason, COUNT(*) AS count
        FROM student_not_continue_reasons
        WHERE category = 'Family'
        GROUP BY reason
        ORDER BY count DESC
    """)

    # 7. Employment Reasons
    employment_reasons = fetch_all("""
        SELECT reason, COUNT(*) AS count
        FROM student_not_continue_reasons
        WHERE category = 'Employment'
        GROUP BY reason
        ORDER BY count DESC
    """)

    # 8. Scholarship & Financial Support Willingness
    scholarship_willingness = fetch_all("""
        SELECT would_continue_if_scholarship AS status, COUNT(*) AS count
        FROM all_students
        WHERE higher_education_decision = 'No' AND would_continue_if_scholarship IS NOT NULL
        GROUP BY would_continue_if_scholarship
    """)

    financial_aid_willingness = fetch_all("""
        SELECT interested_if_financial_aid AS status, COUNT(*) AS count
        FROM all_students
        WHERE higher_education_decision = 'No' AND interested_if_financial_aid IS NOT NULL
        GROUP BY interested_if_financial_aid
    """)

    # 9. Preferred Higher Education Courses (For Continuing Students)
    pref_courses = fetch_all("""
        SELECT pref_degree AS degree, COUNT(*) AS count
        FROM all_students
        WHERE higher_education_decision = 'Yes' AND pref_degree IS NOT NULL
        GROUP BY pref_degree
        ORDER BY count DESC
    """)

    # 10. Preferred Funding Sources
    funding_sources = fetch_all("""
        SELECT funding_source, COUNT(*) AS count
        FROM all_students
        WHERE higher_education_decision = 'Yes' AND funding_source IS NOT NULL
        GROUP BY funding_source
        ORDER BY count DESC
    """)

    # 11. Registration Timeline
    registration_timeline = fetch_all("""
        SELECT CAST(DATE(created_at) AS CHAR) AS reg_date, COUNT(*) AS count
        FROM all_students
        GROUP BY reg_date
        ORDER BY reg_date ASC
        LIMIT 30
    """)

    # 12. ML Predictions Summary (from ml_predictions table)
    ml_preds = fetch_all("""
        SELECT predicted_outcome, COUNT(*) AS count
        FROM ml_predictions
        GROUP BY predicted_outcome
    """)

    return {
        'total': total,
        'continuing': continuing,
        'not_continuing': not_continuing,
        'not_sure': not_sure,
        'pct_continuing': pct_continuing,
        'pct_not_continuing': pct_not_continuing,
        'pct_not_sure': pct_not_sure,
        'top_reasons': top_reasons,
        'category_counts': category_counts,
        'financial_reasons': financial_reasons,
        'financial_affected': fin_affected or {'yes_count': 0, 'no_count': 0},
        'academic_reasons': academic_reasons,
        'family_reasons': family_reasons,
        'employment_reasons': employment_reasons,
        'scholarship_willingness': scholarship_willingness,
        'financial_aid_willingness': financial_aid_willingness,
        'pref_courses': pref_courses,
        'funding_sources': funding_sources,
        'registration_timeline': registration_timeline,
        'ml_preds': ml_preds
    }

def get_chart_data():
    """
    Format and structure chart payloads specifically for Chart.js.
    Returns 9 interactive chart datasets.
    """
    analysis = get_survey_analysis()

    # Chart 1: Decision Distribution Pie
    chart1 = {
        'labels': ['Continue (Yes)', 'Not Continue (No)', 'Not Sure'],
        'datasets': [{
            'data': [analysis['continuing'], analysis['not_continuing'], analysis['not_sure']],
            'backgroundColor': ['#198754', '#dc3545', '#ffc107'],
            'borderColor': ['#ffffff', '#ffffff', '#ffffff'],
            'borderWidth': 2
        }]
    }

    # Chart 2: Top Dropout Reasons Bar Chart
    top_r = analysis['top_reasons'][:8]
    chart2 = {
        'labels': [r['reason'] for r in top_r],
        'datasets': [{
            'label': 'Students Selecting Reason',
            'data': [r['count'] for r in top_r],
            'backgroundColor': '#2a5298',
            'borderRadius': 6
        }]
    }

    # Chart 3: Financial Problems Doughnut Chart
    fin_r = analysis['financial_reasons'][:6]
    chart3 = {
        'labels': [r['reason'] for r in fin_r],
        'datasets': [{
            'data': [r['count'] for r in fin_r],
            'backgroundColor': ['#0d6efd', '#20c997', '#0dcaf0', '#6610f2', '#fd7e14', '#adb5bd']
        }]
    }

    # Chart 4: Academic Reasons Bar Chart
    acad_r = analysis['academic_reasons']
    chart4 = {
        'labels': [r['reason'] for r in acad_r],
        'datasets': [{
            'label': 'Academic Factor Citations',
            'data': [r['count'] for r in acad_r],
            'backgroundColor': '#e63946',
            'borderRadius': 6
        }]
    }

    # Chart 5: Family Reasons Bar Chart
    fam_r = analysis['family_reasons']
    chart5 = {
        'labels': [r['reason'] for r in fam_r],
        'datasets': [{
            'label': 'Family Factor Citations',
            'data': [r['count'] for r in fam_r],
            'backgroundColor': '#f77f00',
            'borderRadius': 6
        }]
    }

    # Chart 6: Preferred Courses Pie Chart
    courses = analysis['pref_courses']
    chart6 = {
        'labels': [c['degree'] for c in courses],
        'datasets': [{
            'data': [c['count'] for c in courses],
            'backgroundColor': ['#3a86ff', '#8338ec', '#ff006e', '#fb5607', '#ffbe0b', '#06d6a0']
        }]
    }

    # Chart 7: Scholarship Willingness Bar Chart
    schol = analysis['scholarship_willingness']
    chart7 = {
        'labels': [s['status'] for s in schol],
        'datasets': [{
            'label': 'Willing to Continue if Scholarship Provided',
            'data': [s['count'] for s in schol],
            'backgroundColor': ['#28a745', '#17a2b8', '#ffc107', '#dc3545'],
            'borderRadius': 6
        }]
    }

    # Chart 8: Registration Timeline Line Chart
    timeline = analysis['registration_timeline']
    chart8 = {
        'labels': [t['reg_date'] for t in timeline],
        'datasets': [{
            'label': 'Registrations per Day',
            'data': [t['count'] for t in timeline],
            'borderColor': '#1e3c72',
            'backgroundColor': 'rgba(30, 60, 114, 0.1)',
            'fill': True,
            'tension': 0.3
        }]
    }

    # Chart 9: ML Predicted Outcomes Bar Chart
    preds = analysis['ml_preds']
    if not preds:
        preds = [
            {'predicted_outcome': 'Continue', 'count': 0},
            {'predicted_outcome': 'Not Continuing', 'count': 0},
            {'predicted_outcome': 'Undecided', 'count': 0}
        ]
    chart9 = {
        'labels': [p['predicted_outcome'] for p in preds],
        'datasets': [{
            'label': 'ML Predictions Evaluated',
            'data': [p['count'] for p in preds],
            'backgroundColor': ['#28a745', '#dc3545', '#ffc107'],
            'borderRadius': 6
        }]
    }

    return {
        'chart1_decision': chart1,
        'chart2_top_reasons': chart2,
        'chart3_financial': chart3,
        'chart4_academic': chart4,
        'chart5_family': chart5,
        'chart6_courses': chart6,
        'chart7_scholarship': chart7,
        'chart8_timeline': chart8,
        'chart9_ml_preds': chart9
    }
