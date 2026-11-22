"""
AI-Based Student Counselling and Recommendation Engine
Strict Problem-to-Solution Diagnostic Engine:
Only generates solutions for the exact barriers/problems selected by the student.
Never introduces unselected or extraneous recommendations.
"""

import json
from datetime import datetime

SCHOLARSHIP_CATALOG = [
    {
        "name": "National Scholarship Portal (NSP) - Central Sector Scheme",
        "eligibility": "Graduates with >= 80th percentile in qualifying exams with family income <= ₹4.5 Lakh/annum.",
        "benefits": "₹20,000 per annum for postgraduate studies.",
        "portal": "https://scholarships.gov.in"
    },
    {
        "name": "Post-Matric Scholarship Scheme (State Government)",
        "eligibility": "Students belonging to SC/ST/OBC/Minority/EWS categories pursuing higher education.",
        "benefits": "Full tuition fee reimbursement and monthly maintenance allowance.",
        "portal": "State SSP / NSP Portals"
    },
    {
        "name": "Vidya Lakshmi Education Loan Scheme (Govt. of India)",
        "eligibility": "Admitted to recognized higher education courses in India or abroad.",
        "benefits": "Collateral-free loans up to ₹7.5 Lakh under CGFSEL with complete interest subsidies (CSIS).",
        "portal": "https://www.vidyalakshmi.co.in"
    },
    {
        "name": "Pragati & Saksham Scholarships (AICTE)",
        "eligibility": "Female students and specially-abled students admitted to technical PG programs (MCA/M.Tech).",
        "benefits": "₹50,000 per annum contingency and tuition support.",
        "portal": "https://www.aicte-india.org"
    }
]

CAREER_PATHWAYS = {
    "MCA": {
        "title": "Master of Computer Applications (MCA)",
        "duration": "2 Years (4 Semesters)",
        "entrance_exams": "NIMCET, MAH-MCA-CET, KMAT, PGCET, CUET-PG",
        "top_roles": ["Cloud Software Engineer", "AI/ML Developer", "Full-Stack Architect", "DevOps Engineer", "Data Scientist"],
        "avg_package": "₹6.5 - ₹16.0 LPA"
    },
    "MSc": {
        "title": "M.Sc Computer Science / Data Science",
        "duration": "2 Years",
        "entrance_exams": "CUET-PG, University Specific Entrances, IIT-JAM",
        "top_roles": ["Research Associate", "Machine Learning Specialist", "Algorithm Developer", "Biostatistics Analyst"],
        "avg_package": "₹5.5 - ₹14.0 LPA"
    },
    "MBA": {
        "title": "Master of Business Administration (Tech/Systems)",
        "duration": "2 Years",
        "entrance_exams": "CAT, MAT, XAT, CMAT, PGCET",
        "top_roles": ["IT Product Manager", "Business Analyst", "Technology Consultant", "Operations Lead"],
        "avg_package": "₹7.0 - ₹18.0 LPA"
    }
}

def generate_student_counselling(student_data, selected_reasons=None):
    """
    Generate counselling advice strictly grounded in the student's selected decision and reasons.
    If a student selects only Financial reasons, solutions MUST be strictly Financial.
    No extraneous recommendations (hostel, travel, exams, remedial classes) are ever included.
    """
    decision = student_data.get('higher_education_decision', 'Not Sure')
    student_name = student_data.get('student_name', 'Student')
    qualification = student_data.get('current_qualification', 'Undergraduate Degree')

    recommendations = []
    scholarships = []
    pathways = []
    action_items = []
    primary_category = "General Academic Guidance"

    # =========================================================================
    # CASE 1: Student Intends to Continue Higher Education ('Yes')
    # =========================================================================
    if decision == 'Yes':
        pref_degree = student_data.get('pref_degree', 'MCA')
        pref_course = student_data.get('pref_course', 'Master of Computer Applications')
        funding = student_data.get('funding_source', 'Family')
        
        primary_category = "Higher Education Advancement & Specialization"

        recommendations.append({
            "title": f"Specialization Roadmaps for {pref_degree}",
            "details": f"Focus on advanced specializations in {pref_course} (e.g., Cloud Systems, AI/ML, Data Engineering) to maximize campus placement outcomes.",
            "icon": "bi-mortarboard-fill",
            "badge": "Specialization"
        })

        if funding in ['Education Loan', 'Scholarship']:
            scholarships = SCHOLARSHIP_CATALOG[:3]
            recommendations.append({
                "title": "Scholarship & Education Loan Guidance",
                "details": "Explore the National Scholarship Portal (scholarships.gov.in) and Vidya Lakshmi portal for education loan interest subsidies.",
                "icon": "bi-cash-coin",
                "badge": "Funding Guidance"
            })

        action_items = [
            f"Review admission schedules and entrance examination syllabus for {pref_degree}.",
            "Build a technical project portfolio on GitHub to highlight your software development skills.",
            "Obtain letters of recommendation from undergraduate faculty mentors."
        ]

        if pref_degree in CAREER_PATHWAYS:
            pathways.append(CAREER_PATHWAYS[pref_degree])

        personalized_text = (
            f"Dear {student_name}, congratulations on your decision to pursue {pref_course}. "
            f"Advancing your studies beyond your {qualification} will qualify you for senior engineering, "
            f"data science, and leadership positions. We recommend aligning your preparation with national "
            f"entrance examinations and exploring merit scholarships to optimize your academic trajectory."
        )

    # =========================================================================
    # CASE 2: Student Does Not Want to Continue ('No')
    # STRICT PROBLEM-TO-SOLUTION MATCHING: Only address chosen barrier categories!
    # If student chooses "I don't have financial problems", NEVER give financial solutions!
    # =========================================================================
    elif decision == 'No':
        # Extract strictly the categories chosen by the student
        categories_detected = set()
        if selected_reasons:
            for r in selected_reasons:
                cat = r.get('category', '').strip()
                r_text = r.get('reason', '').lower()
                # If reason explicitly states no problem, do not treat as an active barrier
                if 'no financial' in r_text or "don't have" in r_text or 'no problem' in r_text:
                    continue
                if cat:
                    categories_detected.add(cat)

        # Check explicit "no problem" indicators for Financial
        has_no_financial = (
            student_data.get('no_problem_financial') == 'yes' or
            student_data.get('financial_problems_affecting') == 'No' or
            any('no financial' in r.get('reason', '').lower() for r in (selected_reasons or []))
        )
        if has_no_financial:
            categories_detected.discard('Financial')

        # Check explicit "no problem" indicators for Family
        has_no_family = (
            student_data.get('no_problem_family') == 'yes' or
            student_data.get('need_to_work_for_family') == 'No' or
            any('no family' in r.get('reason', '').lower() for r in (selected_reasons or []))
        )
        if has_no_family:
            categories_detected.discard('Family')

        # Fallback to direct financial survey responses ONLY IF NOT explicitly rejected
        if not has_no_financial and not categories_detected and student_data.get('financial_problems_affecting') == 'Yes':
            categories_detected.add('Financial')

        addressed_barriers = []

        # ---------------------------------------------------------------------
        # 1. FINANCIAL BARRIERS ONLY
        # ---------------------------------------------------------------------
        if 'Financial' in categories_detected:
            addressed_barriers.append("Financial Constraints")
            primary_category = "Financial Assistance & Scholarship Guidance"
            scholarships = SCHOLARSHIP_CATALOG  # Give full scholarship catalog

            recommendations.append({
                "title": "Government Merit-cum-Means & Post-Matric Scholarships",
                "details": "You are eligible to apply for central and state scholarship schemes that provide up to 100% tuition fee reimbursement and annual maintenance stipends.",
                "icon": "bi-wallet2",
                "badge": "Scholarship"
            })
            recommendations.append({
                "title": "Government-Subsidized Education Loans (Vidya Lakshmi Portal)",
                "details": "Under the Central Sector Interest Subsidy (CSIS) scheme, eligible students receive complete interest subsidies during the entire study period with zero collateral required up to ₹7.5 Lakh.",
                "icon": "bi-bank",
                "badge": "Education Loan"
            })
            recommendations.append({
                "title": "Institutional Fee Payment Flexibility & Concessions",
                "details": "Government and university-affiliated departments offer term-wise fee installment options and student welfare fee reduction schemes upon application.",
                "icon": "bi-cash-coin",
                "badge": "Fee Concession"
            })

            action_items.extend([
                "Register on the National Scholarship Portal (scholarships.gov.in) to verify state and central scheme application deadlines.",
                "Explore subsidized education loans through the Vidya Lakshmi single-window portal (vidyalakshmi.co.in).",
                "Consult the college student welfare office for fee installment or concession facilities."
            ])

        # ---------------------------------------------------------------------
        # 2. FAMILY RESPONSIBILITIES ONLY
        # ---------------------------------------------------------------------
        if 'Family' in categories_detected:
            addressed_barriers.append("Family Responsibilities")
            if primary_category == "General Academic Guidance":
                primary_category = "Flexible & Distance Education for Family Commitments"

            recommendations.append({
                "title": "Accredited Distance Education (IGNOU / State Open Universities)",
                "details": "Pursue UGC-DEB recognized Master's degrees from home, allowing you to fulfill family responsibilities without campus relocation.",
                "icon": "bi-house-heart",
                "badge": "Distance Learning"
            })
            recommendations.append({
                "title": "UGC-Approved Online Degree Programs",
                "details": "Study through live and recorded virtual classes at your own pace while residing with and supporting your family.",
                "icon": "bi-laptop",
                "badge": "Online Degree"
            })

            action_items.extend([
                "Review UGC-DEB recognized Open University Master's prospectuses (e.g. IGNOU, KSOU).",
                "Discuss flexible home-based study schedules with family members."
            ])

        # ---------------------------------------------------------------------
        # 3. ACADEMIC CHALLENGES ONLY
        # ---------------------------------------------------------------------
        if 'Academic' in categories_detected:
            addressed_barriers.append("Academic Difficulties")
            if primary_category == "General Academic Guidance":
                primary_category = "Academic Mentoring & Remedial Support"

            recommendations.append({
                "title": "Remedial Coaching & Backlog Clearance Clinics",
                "details": "Departmental remedial tutorials and peer study groups designed to help clear pending subjects and master complex topics.",
                "icon": "bi-journal-bookmark",
                "badge": "Remedial Coaching"
            })
            recommendations.append({
                "title": "Faculty Academic Mentoring",
                "details": "One-on-one academic mentoring with faculty advisors to rebuild subject confidence and develop effective study plans.",
                "icon": "bi-person-badge",
                "badge": "Faculty Mentoring"
            })
            recommendations.append({
                "title": "Free Foundational Learning Resources (NPTEL / SWAYAM)",
                "details": "Free government certified online video lectures and foundational courses to strengthen subject fundamentals.",
                "icon": "bi-book",
                "badge": "Learning Resources"
            })

            action_items.extend([
                "Schedule an academic mentoring session with your department faculty advisor.",
                "Enroll in supplementary foundational modules on the SWAYAM / NPTEL platform."
            ])

        # ---------------------------------------------------------------------
        # 4. EMPLOYMENT & IMMEDIATE INCOME NEED ONLY
        # ---------------------------------------------------------------------
        if 'Employment' in categories_detected:
            addressed_barriers.append("Employment & Income Urgency")
            if primary_category == "General Academic Guidance":
                primary_category = "Work-Integrated & Evening Degree Programs"

            recommendations.append({
                "title": "Evening Colleges & Part-Time Master's Programs",
                "details": "University evening postgraduate courses allow you to work during the day, earn an immediate income, and attend classes in the evening.",
                "icon": "bi-briefcase-fill",
                "badge": "Work-Study"
            })
            recommendations.append({
                "title": "Work-Integrated Learning Programs (WILP)",
                "details": "Industry-sponsored programs that sponsor your Master's degree tuition while providing full-time employment and monthly salary.",
                "icon": "bi-building-check",
                "badge": "Industry Sponsored"
            })

            action_items.extend([
                "Explore evening postgraduate college admissions in your local university jurisdiction.",
                "Check corporate work-integrated learning opportunities (e.g. Wipro WILP, TCS Ignite, BITS WILP)."
            ])

        # ---------------------------------------------------------------------
        # 5. ACCESSIBILITY & TRANSPORTATION BARRIERS ONLY
        # ---------------------------------------------------------------------
        if 'Accessibility' in categories_detected:
            addressed_barriers.append("Accessibility & Commute Constraints")
            if primary_category == "General Academic Guidance":
                primary_category = "Local Centers & Commute Assistance"

            recommendations.append({
                "title": "Nearby University Study Centers & Local Campuses",
                "details": "Explore affiliated colleges and university extension centers located within your home district to eliminate long-distance travel.",
                "icon": "bi-geo-alt-fill",
                "badge": "Local Study"
            })
            recommendations.append({
                "title": "Student Transport Concessions & Travel Passes",
                "details": "Avail state government subsidized student bus/rail passes to significantly reduce daily commute expenses and travel friction.",
                "icon": "bi-bus-front",
                "badge": "Travel Pass"
            })

            action_items.extend([
                "Apply for state transport department student bus/train concession pass.",
                "Identify accredited postgraduate colleges within a 15 km radius of your residence."
            ])

        # ---------------------------------------------------------------------
        # 6. PERSONAL WELLBEING / HEALTH ONLY
        # ---------------------------------------------------------------------
        if 'Personal' in categories_detected:
            addressed_barriers.append("Personal Well-being")
            if primary_category == "General Academic Guidance":
                primary_category = "Student Wellness & Support"

            recommendations.append({
                "title": "Confidential Student Counselling & Wellness Support",
                "details": "Access professional university wellness counselors for confidential guidance, stress management, and personal support.",
                "icon": "bi-heart-pulse",
                "badge": "Wellness"
            })
            recommendations.append({
                "title": "Flexible Enrollment & Gap-Year / Deferral Options",
                "details": "Explore flexible semester deferrals or medical leave provisions to prioritize your personal well-being without losing academic eligibility.",
                "icon": "bi-clock-history",
                "badge": "Flexibility"
            })

            action_items.extend([
                "Connect with the university student welfare and counselling center."
            ])

        # ---------------------------------------------------------------------
        # 7. INSTITUTIONAL & ADMISSION CONSTRAINTS ONLY
        # ---------------------------------------------------------------------
        if 'Institutional' in categories_detected:
            addressed_barriers.append("Institutional & Admission Factors")
            if primary_category == "General Academic Guidance":
                primary_category = "Alternative Admissions & Institutional Guidance"

            recommendations.append({
                "title": "Alternative Accredited Institutions & Counseling Rounds",
                "details": "Guidance on subsequent counseling rounds, spot admissions, and affiliated autonomous colleges offering your preferred course.",
                "icon": "bi-building",
                "badge": "Admissions"
            })
            recommendations.append({
                "title": "Multi-University Course Equivalency Mapping",
                "details": "Assistance in identifying equivalent high-demand postgraduate programs across state and central universities.",
                "icon": "bi-diagram-2",
                "badge": "Course Options"
            })

            action_items.extend([
                "Attend university spot admission and institutional counseling rounds."
            ])

        # ---------------------------------------------------------------------
        # 8. OTHER REASONS (Awareness, Peer Guidance)
        # ---------------------------------------------------------------------
        if 'Other' in categories_detected and not recommendations:
            addressed_barriers.append("Career Awareness")
            primary_category = "Higher Education Awareness & Career Mentoring"

            recommendations.append({
                "title": "Postgraduate Career & ROI Orientation",
                "details": "Comprehensive guidance on the long-term career trajectory, job market value, and salary progression unlocked by higher education.",
                "icon": "bi-compass",
                "badge": "Orientation"
            })
            action_items.extend([
                "Attend postgraduate career orientation webinars and alumni guidance sessions."
            ])

        # Default fallback if NO reasons were selected at all
        if not recommendations:
            recommendations.append({
                "title": "One-on-One Academic Counselling Discussion",
                "details": "Meet with a faculty advisor to review your individual concerns and discuss tailored opportunities.",
                "icon": "bi-person-badge",
                "badge": "Counselling"
            })
            action_items.append("Schedule an appointment with the Student Welfare Officer.")

        # Build tailored narrative strictly reflecting ONLY the selected problems
        if 'Financial' in categories_detected and len(categories_detected) == 1:
            personalized_text = (
                f"Dear {student_name}, we have reviewed your response indicating that financial problems are the primary "
                f"reason for not continuing higher education after your {qualification}. We have tailored our advisory strictly "
                f"to financial solutions: multiple central and state government scholarships (such as the National Scholarship Portal "
                f"and Post-Matric schemes), zero-interest collateral-free education loans under the Vidya Lakshmi portal, and institutional "
                f"fee installment options exist to cover your entire tuition and educational expenses. Review the financial assistance "
                f"options below to continue your Master's degree without financial stress."
            )
        elif addressed_barriers:
            barriers_str = " and ".join(addressed_barriers)
            personalized_text = (
                f"Dear {student_name}, we acknowledge the specific considerations ({barriers_str}) that have influenced your decision "
                f"regarding higher education after completing your {qualification}. Our advisory cell has compiled targeted, evidence-based "
                f"solutions addressing strictly these identified areas below to assist you in overcoming these specific hurdles."
            )
        else:
            personalized_text = (
                f"Dear {student_name}, we acknowledge your decision regarding higher education. "
                f"The advisory cell is available to discuss any individual concerns and provide suitable options."
            )

    # =========================================================================
    # CASE 3: Student Is Not Sure ('Not Sure')
    # =========================================================================
    else:
        primary_category = "Career Discovery & Decision-Making Clarification"

        recommendations.append({
            "title": "One-on-One Professional Career Guidance",
            "details": "Participate in institutional career assessments to match your skills with current industry demands and understand postgraduate return-on-investment.",
            "icon": "bi-compass",
            "badge": "Guidance"
        })

        if student_data.get('not_sure_financial_difficulties') == 'Yes':
            scholarships = SCHOLARSHIP_CATALOG[:2]
            recommendations.append({
                "title": "Pre-Admission Scholarship Feasibility Assessment",
                "details": "Determine your eligibility for fee waivers prior to enrollment to eliminate tuition unpredictability.",
                "icon": "bi-cash-coin",
                "badge": "Financial Clarity"
            })

        action_items = [
            "Attend postgraduate informational webinars and alumni career talks.",
            "Review placement statistics for MCA/MSc graduates over the last 3 years.",
            "Schedule a counseling discussion before the final entrance exam application deadlines."
        ]

        pathways = [CAREER_PATHWAYS["MCA"], CAREER_PATHWAYS["MSc"]]

        personalized_text = (
            f"Dear {student_name}, feeling uncertain about continuing higher education after completing your {qualification} is completely natural. "
            f"We encourage you to review the career pathways and scholarship support options below to assist you in making an informed, confident decision."
        )

    return {
        "student_id": student_data.get('student_id'),
        "student_name": student_name,
        "decision": decision,
        "primary_category": primary_category,
        "personalized_text": personalized_text,
        "recommendations": recommendations,
        "scholarships": scholarships,
        "pathways": pathways,
        "action_items": action_items,
        "generated_at": datetime.now().strftime("%d-%b-%Y %I:%M %p")
    }
