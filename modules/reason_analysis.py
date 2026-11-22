import logging
from database.db_connection import fetch_all, fetch_one
from modules.data_visualization import PALETTE

logger = logging.getLogger(__name__)

def get_non_continuation_reason_analysis():
    """
    In-depth analysis of non-continuing students across Financial, Motivation,
    Employment, Academic, and Special Needs barriers.
    """
    # 1. Total Non-Continuing Students
    count_sql = "SELECT COUNT(*) AS total_non_cont FROM students WHERE Higher_Education_Continuation = 'No';"
    count_row = fetch_one(count_sql)
    total_non_cont = int(count_row['total_non_cont'] or 0) if count_row else 0

    if total_non_cont == 0:
        return {'is_empty': True, 'total_non_continuing': 0}

    # 2. Detailed Multi-Reason Breakdown on Non-Continuing Students
    reasons_sql = """
        SELECT
            -- Financial Barrier: Delayed Fee, Debtor, Income <= 30k, or No Aid
            SUM(CASE WHEN Tuition_Fee_Status = 'Delayed' OR Debtor_Status = 'Yes' OR Family_Income_INR <= 30000 
                     THEN 1 ELSE 0 END) AS financial_count,
            
            -- Motivation Barrier: Low Motivation, Low Engagement, or Poor Time Management
            SUM(CASE WHEN Motivation = 'Low' OR Student_Engagement = 'Low' OR Time_Management = 'Poor'
                     THEN 1 ELSE 0 END) AS motivation_count,
            
            -- Career / Employment Barrier: Career Change = Yes, Second Career = Yes, or Daily Wage/Unemployed parent
            SUM(CASE WHEN Career_Change = 'Yes' OR Second_Career = 'Yes' OR Father_Occupation IN ('Daily Wage', 'Unemployed')
                     THEN 1 ELSE 0 END) AS employment_count,
            
            -- Academic Deficit Barrier: Failed Courses > 0, Low Performance, or Attendance < 75
            SUM(CASE WHEN Number_of_Failed_Courses > 0 OR Academic_Performance IN ('Low', 'Very Low') OR Attendance_Percentage < 75.0
                     THEN 1 ELSE 0 END) AS academic_count,
            
            -- Special Needs / Accessibility Barrier: Educational Special Needs or Disability
            SUM(CASE WHEN Educational_Special_Needs = 'Yes' OR Disability = 'Yes'
                     THEN 1 ELSE 0 END) AS special_needs_count
        FROM students
        WHERE Higher_Education_Continuation = 'No';
    """
    reasons_res = fetch_one(reasons_sql)

    fin_count = int(reasons_res['financial_count'] or 0)
    mot_count = int(reasons_res['motivation_count'] or 0)
    emp_count = int(reasons_res['employment_count'] or 0)
    acad_count = int(reasons_res['academic_count'] or 0)
    spec_count = int(reasons_res['special_needs_count'] or 0)

    fin_pct = round((fin_count / total_non_cont) * 100, 2)
    mot_pct = round((mot_count / total_non_cont) * 100, 2)
    emp_pct = round((emp_count / total_non_cont) * 100, 2)
    acad_pct = round((acad_count / total_non_cont) * 100, 2)
    spec_pct = round((spec_count / total_non_cont) * 100, 2)

    # Determine Most Common Reason
    reasons_list = [
        {'name': 'Financial Difficulties', 'count': fin_count, 'pct': fin_pct, 'category': 'Financial'},
        {'name': 'Self-Motivation & Engagement Issues', 'count': mot_count, 'pct': mot_pct, 'category': 'Motivation'},
        {'name': 'Academic Difficulties & Backlogs', 'count': acad_count, 'pct': acad_pct, 'category': 'Academic'},
        {'name': 'Career Transition / Employment Urgency', 'count': emp_count, 'pct': emp_pct, 'category': 'Employment'},
        {'name': 'Special Educational Needs & Accessibility', 'count': spec_count, 'pct': spec_pct, 'category': 'Special Needs'}
    ]
    reasons_sorted = sorted(reasons_list, key=lambda x: x['count'], reverse=True)
    most_common_reason = reasons_sorted[0] if reasons_sorted else None

    # Multi-barrier overlap statistics
    overlap_sql = """
        SELECT
            SUM(CASE WHEN (Tuition_Fee_Status = 'Delayed' OR Debtor_Status = 'Yes' OR Family_Income_INR <= 30000)
                      AND (Motivation = 'Low' OR Student_Engagement = 'Low') THEN 1 ELSE 0 END) AS fin_and_mot,
            SUM(CASE WHEN (Tuition_Fee_Status = 'Delayed' OR Debtor_Status = 'Yes')
                      AND (Number_of_Failed_Courses > 0) THEN 1 ELSE 0 END) AS fin_and_acad,
            SUM(CASE WHEN (Motivation = 'Low')
                      AND (Number_of_Failed_Courses > 0) THEN 1 ELSE 0 END) AS mot_and_acad
        FROM students
        WHERE Higher_Education_Continuation = 'No';
    """
    overlap_res = fetch_one(overlap_sql)

    # 3. Counselling Recommendation Distribution (from counselling_recommendations table or simulated from student barrier flags)
    counsel_dist_sql = """
        SELECT 
            recommendation_category,
            COUNT(*) as total
        FROM counselling_recommendations
        GROUP BY recommendation_category
        ORDER BY total DESC;
    """
    counsel_rows = fetch_all(counsel_dist_sql)
    
    # If counselling_recommendations table is currently empty, calculate from student barrier distribution
    if not counsel_rows or len(counsel_rows) == 0:
        counsel_dist = [
            {'category': 'Financial Problem Counselling & Scholarship Guidance', 'count': fin_count},
            {'category': 'Academic Remedial & Special Needs Support Counselling', 'count': acad_count},
            {'category': 'Self-Motivation Counselling & Academic Mentoring', 'count': mot_count},
            {'category': 'Job & Employment Problem Counselling (Career Guidance)', 'count': emp_count}
        ]
    else:
        counsel_dist = [{'category': r['recommendation_category'], 'count': int(r['total'])} for r in counsel_rows]

    # 4. Attribute-wise Breakdown table for Non-Continuing Students
    dept_breakdown_sql = """
        SELECT 
            Department,
            COUNT(*) AS count,
            ROUND(COUNT(*) * 100.0 / %s, 1) AS pct_of_non_cont
        FROM students
        WHERE Higher_Education_Continuation = 'No'
        GROUP BY Department
        ORDER BY count DESC;
    """
    dept_breakdown = fetch_all(dept_breakdown_sql, (total_non_cont,))

    return {
        'is_empty': False,
        'total_non_continuing': total_non_cont,
        'financial': {'count': fin_count, 'pct': fin_pct},
        'motivation': {'count': mot_count, 'pct': mot_pct},
        'employment': {'count': emp_count, 'pct': emp_pct},
        'academic': {'count': acad_count, 'pct': acad_pct},
        'special_needs': {'count': spec_count, 'pct': spec_pct},
        'reasons_sorted': reasons_sorted,
        'most_common_reason': most_common_reason,
        'overlap_data': overlap_res,
        'counselling_distribution': counsel_dist,
        'department_breakdown': dept_breakdown,
        'overlap_explanation': (
            "IMPORTANT: An individual student may experience multiple overlapping barriers simultaneously "
            "(e.g., both financial strain and academic backlogs). Therefore, the sum of category percentages "
            "exceeds 100% due to multi-factor risk profiles."
        )
    }

def get_reason_charts_data():
    """Generate Chart.js payloads for Non-Continuation Reason Analysis dashboard."""
    analysis = get_non_continuation_reason_analysis()
    if analysis.get('is_empty'):
        return {}

    labels = [r['name'] for r in analysis['reasons_sorted']]
    counts = [r['count'] for r in analysis['reasons_sorted']]
    percentages = [r['pct'] for r in analysis['reasons_sorted']]

    # 1. Reason-wise Pie Chart
    pie_chart = {
        'labels': labels,
        'datasets': [{
            'data': counts,
            'backgroundColor': [
                PALETTE['danger'], PALETTE['warning'], PALETTE['primary'],
                PALETTE['secondary'], PALETTE['accent']
            ],
            'hoverOffset': 8
        }]
    }

    # 2. Reason-wise Bar Chart
    bar_chart = {
        'labels': labels,
        'datasets': [{
            'label': 'Number of Affected Non-Continuing Students',
            'data': counts,
            'backgroundColor': PALETTE['primary'],
            'borderColor': PALETTE['secondary'],
            'borderWidth': 1
        }]
    }

    # 3. Percentage Comparison Chart
    pct_chart = {
        'labels': labels,
        'datasets': [{
            'label': '% of Non-Continuing Students Affected',
            'data': percentages,
            'backgroundColor': PALETTE['secondary'],
            'borderColor': PALETTE['primary'],
            'borderWidth': 1
        }]
    }

    # 4. Counselling Recommendation Distribution Chart
    c_labels = [c['category'].split('(')[0].split('&')[0].strip() for c in analysis['counselling_distribution']]
    c_counts = [c['count'] for c in analysis['counselling_distribution']]
    counsel_chart = {
        'labels': c_labels,
        'datasets': [{
            'label': 'Recommended Counselling Interventions',
            'data': c_counts,
            'backgroundColor': PALETTE['chart_colors'][:len(c_labels)]
        }]
    }

    return {
        'pie_chart': pie_chart,
        'bar_chart': bar_chart,
        'pct_chart': pct_chart,
        'counsel_chart': counsel_chart
    }
