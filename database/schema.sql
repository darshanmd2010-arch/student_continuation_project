-- Database Schema for AI-Based Higher Education Continuation Prediction and Student Counselling System
-- Database Engine: MySQL 8.0+

CREATE DATABASE IF NOT EXISTS student_continuation_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE student_continuation_db;

-- 1. Master Table: all_students
-- Every registered student record is permanently stored here first.
CREATE TABLE IF NOT EXISTS all_students (
    student_id VARCHAR(50) NOT NULL PRIMARY KEY,
    student_name VARCHAR(150) NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    email VARCHAR(150) NOT NULL,
    mobile_number VARCHAR(30) NOT NULL,
    address TEXT,
    district VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    current_qualification VARCHAR(100) NOT NULL,
    college_name VARCHAR(200) NOT NULL,
    graduation_year INT NOT NULL,
    
    -- Higher Education Decision ('Yes', 'No', 'Not Sure')
    higher_education_decision VARCHAR(20) NOT NULL,
    
    -- Continue Higher Education Attributes (Populated when decision = 'Yes')
    pref_course VARCHAR(150) DEFAULT NULL,
    pref_degree VARCHAR(50) DEFAULT NULL,
    pref_college_type VARCHAR(50) DEFAULT NULL,
    pref_study_mode VARCHAR(50) DEFAULT NULL,
    pref_location VARCHAR(50) DEFAULT NULL,
    funding_source VARCHAR(50) DEFAULT NULL,
    admission_status VARCHAR(50) DEFAULT NULL,
    expected_admission_year INT DEFAULT NULL,
    continue_reason TEXT DEFAULT NULL,
    
    -- Not Continue Additional Questions (Populated when decision = 'No')
    financial_problems_affecting VARCHAR(20) DEFAULT NULL,
    need_to_work_for_family VARCHAR(20) DEFAULT NULL,
    interested_if_financial_aid VARCHAR(20) DEFAULT NULL,
    would_continue_if_scholarship VARCHAR(20) DEFAULT NULL,
    support_encouraging_continuation TEXT DEFAULT NULL,
    additional_comments TEXT DEFAULT NULL,
    
    -- Not Sure Questions (Populated when decision = 'Not Sure')
    not_sure_uncertainty_reasons TEXT DEFAULT NULL,
    not_sure_financial_difficulties VARCHAR(20) DEFAULT NULL,
    not_sure_career_guidance VARCHAR(20) DEFAULT NULL,
    not_sure_interest_with_support VARCHAR(20) DEFAULT NULL,
    not_sure_encouraging_factors TEXT DEFAULT NULL,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_decision (higher_education_decision),
    INDEX idx_district (district),
    INDEX idx_qualification (current_qualification),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Relational Table: student_not_continue_reasons
-- Stores categorized multiple selected reasons for students who choose 'No'
CREATE TABLE IF NOT EXISTS student_not_continue_reasons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL,
    reason VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_student_reason (student_id),
    INDEX idx_category (category),
    CONSTRAINT fk_reason_all_students
        FOREIGN KEY (student_id) REFERENCES all_students(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Relational Table: student_counselling_records
-- Stores generated counselling recommendations and guidance letters
CREATE TABLE IF NOT EXISTS student_counselling_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL,
    decision VARCHAR(20) NOT NULL,
    primary_category VARCHAR(100) NOT NULL,
    identified_reasons TEXT NOT NULL,
    recommendations TEXT NOT NULL,
    scholarship_guidance TEXT DEFAULT NULL,
    career_pathways TEXT DEFAULT NULL,
    counsellor_notes TEXT DEFAULT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_counsel_all_students (student_id),
    CONSTRAINT fk_counsel_all_students
        FOREIGN KEY (student_id) REFERENCES all_students(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Admin Users Table
CREATE TABLE IF NOT EXISTS admin_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'Administrator',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Machine Learning Historical Prediction Logs Table
CREATE TABLE IF NOT EXISTS ml_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_ref VARCHAR(100) DEFAULT NULL,
    predicted_outcome VARCHAR(50) NOT NULL,
    confidence_score FLOAT NOT NULL,
    prob_graduate FLOAT NOT NULL,
    prob_dropout FLOAT NOT NULL,
    prob_enrolled FLOAT NOT NULL,
    risk_level VARCHAR(30) NOT NULL,
    top_factors_json TEXT DEFAULT NULL,
    input_features_json TEXT DEFAULT NULL,
    predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_outcome (predicted_outcome),
    INDEX idx_risk (risk_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
