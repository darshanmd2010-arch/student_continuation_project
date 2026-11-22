"""
PDF & Report Generation Service
Generates publication-quality institutional reports and individual student counselling letters.
"""

import io
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

def generate_student_pdf_report(student_data, counselling_data):
    """
    Generates a formal PDF Counselling Dossier for an individual student.
    Returns bytes buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1e3c72')
    )
    
    sub_header_style = ParagraphStyle(
        'SubHeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#555555')
    )
    
    section_title = ParagraphStyle(
        'SectionTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#2a5298'),
        spaceBefore=10,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        alignment=TA_JUSTIFY,
        textColor=colors.HexColor('#222222')
    )
    
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#1e3c72')
    )

    elements = []

    # Title & Header
    elements.append(Paragraph("AI-BASED HIGHER EDUCATION ADVISORY SYSTEM", header_style))
    elements.append(Paragraph("Department of Student Welfare & Academic Counselling | Official Dossier", sub_header_style))
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1e3c72'), spaceAfter=12))

    # Basic Info Table
    elements.append(Paragraph("1. Student Profile Information", section_title))
    
    data_profile = [
        [Paragraph("Student ID:", table_cell_bold), Paragraph(student_data.get('student_id', 'N/A'), table_cell),
         Paragraph("Full Name:", table_cell_bold), Paragraph(student_data.get('student_name', 'N/A'), table_cell)],
        [Paragraph("Age / Gender:", table_cell_bold), Paragraph(f"{student_data.get('age', 'N/A')} / {student_data.get('gender', 'N/A')}", table_cell),
         Paragraph("Mobile / Email:", table_cell_bold), Paragraph(f"{student_data.get('mobile_number', 'N/A')}<br/>{student_data.get('email', 'N/A')}", table_cell)],
        [Paragraph("College Name:", table_cell_bold), Paragraph(student_data.get('college_name', 'N/A'), table_cell),
         Paragraph("Qualification / Year:", table_cell_bold), Paragraph(f"{student_data.get('current_qualification', 'N/A')} ({student_data.get('graduation_year', 'N/A')})", table_cell)],
        [Paragraph("District / State:", table_cell_bold), Paragraph(f"{student_data.get('district', 'N/A')}, {student_data.get('state', 'N/A')}", table_cell),
         Paragraph("Continuation Choice:", table_cell_bold), Paragraph(f"<b>{student_data.get('higher_education_decision', 'N/A')}</b>", table_cell)]
    ]
    
    t_profile = Table(data_profile, colWidths=[110, 160, 110, 160])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e9ecef')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_profile)
    elements.append(Spacer(1, 10))

    # 2. Decision Specific Attributes / Identified Barriers
    decision = student_data.get('higher_education_decision')
    elements.append(Paragraph("2. Decision Analysis & Underlying Factors", section_title))
    
    if decision == 'Yes':
        continue_data = [
            [Paragraph("Preferred Degree / Course:", table_cell_bold), Paragraph(f"{student_data.get('pref_degree', 'N/A')} - {student_data.get('pref_course', 'N/A')}", table_cell)],
            [Paragraph("College Type & Study Mode:", table_cell_bold), Paragraph(f"{student_data.get('pref_college_type', 'N/A')} | {student_data.get('pref_study_mode', 'N/A')}", table_cell)],
            [Paragraph("Preferred Location & Funding:", table_cell_bold), Paragraph(f"{student_data.get('pref_location', 'N/A')} | Funding: {student_data.get('funding_source', 'N/A')}", table_cell)],
            [Paragraph("Admission Status & Target Year:", table_cell_bold), Paragraph(f"{student_data.get('admission_status', 'N/A')} (Expected: {student_data.get('expected_admission_year', 'N/A')})", table_cell)],
            [Paragraph("Motivation for Continuation:", table_cell_bold), Paragraph(student_data.get('continue_reason', 'Academic advancement'), table_cell)]
        ]
        t_cont = Table(continue_data, colWidths=[180, 360])
        t_cont.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ffffff')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e9ecef')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_cont)

    elif decision == 'No':
        reasons = student_data.get('reasons', [])
        reason_rows = [[Paragraph("Category", table_cell_bold), Paragraph("Identified Discontinuation Reason", table_cell_bold)]]
        for r in reasons:
            reason_rows.append([
                Paragraph(f"<b>{r.get('category')}</b>", table_cell),
                Paragraph(r.get('reason'), table_cell)
            ])
        if len(reason_rows) == 1:
            reason_rows.append([Paragraph("General", table_cell), Paragraph("No specific reason checked.", table_cell)])
            
        t_reasons = Table(reason_rows, colWidths=[140, 400])
        t_reasons.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e3e5')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e9ecef')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_reasons)
        
        # Additional responses
        elements.append(Spacer(1, 6))
        support_text = (
            f"<b>Financial problems affecting education:</b> {student_data.get('financial_problems_affecting', 'N/A')} | "
            f"<b>Work needed for family:</b> {student_data.get('need_to_work_for_family', 'N/A')}<br/>"
            f"<b>Willing if scholarship provided:</b> {student_data.get('would_continue_if_scholarship', 'N/A')} | "
            f"<b>Support requested:</b> {student_data.get('support_encouraging_continuation', 'None specified')}"
        )
        elements.append(Paragraph(support_text, body_style))

    else:
        elements.append(Paragraph(
            f"<b>Uncertainty Reasons:</b> {student_data.get('not_sure_uncertainty_reasons', 'N/A')}<br/>"
            f"<b>Financial Difficulties:</b> {student_data.get('not_sure_financial_difficulties', 'N/A')} | "
            f"<b>Career Guidance Available:</b> {student_data.get('not_sure_career_guidance', 'N/A')}<br/>"
            f"<b>Encouraging Factor:</b> {student_data.get('not_sure_encouraging_factors', 'N/A')}",
            body_style
        ))

    elements.append(Spacer(1, 10))

    # 3. AI Counselling & Recommendation Output
    elements.append(Paragraph("3. AI-Assisted Counselling & Actionable Interventions", section_title))
    elements.append(Paragraph(counselling_data.get('personalized_text', ''), body_style))
    elements.append(Spacer(1, 6))

    recs = counselling_data.get('recommendations', [])
    for rec in recs:
        rec_content = f"<b>• {rec.get('title')}:</b> {rec.get('details')}"
        elements.append(Paragraph(rec_content, body_style))
        elements.append(Spacer(1, 3))

    elements.append(Spacer(1, 6))

    # Action Items
    action_items = counselling_data.get('action_items', [])
    if action_items:
        elements.append(Paragraph("<b>Prescribed Immediate Action Items:</b>", table_cell_bold))
        for act in action_items:
            elements.append(Paragraph(f"[  ] {act}", body_style))
            elements.append(Spacer(1, 2))

    # Sign-off / Disclaimer
    elements.append(Spacer(1, 14))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#999999'), spaceAfter=8))
    elements.append(Paragraph(
        f"Generated automatically on: {datetime.now().strftime('%d-%b-%Y at %I:%M %p')} | "
        "Verified by Department Academic Counselling Advisory Cell.",
        sub_header_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
