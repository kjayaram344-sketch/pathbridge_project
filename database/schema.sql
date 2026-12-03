-- PathBridge: Education-to-Employment & Dropout Prevention Database Schema
-- Compatible with MySQL 8+ / PostgreSQL 14+

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    login_id VARCHAR(32) UNIQUE NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'counselor', 'trainer', 'employer', 'admin') NOT NULL DEFAULT 'student',
    education_level VARCHAR(100),
    skills TEXT,          -- Comma-separated or JSON string of skills
    interests TEXT,       -- Comma-separated interests
    career_goal VARCHAR(160),
    location VARCHAR(120),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    token_hash CHAR(64) PRIMARY KEY,
    user_id INT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE student_risk_indicators (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    attendance_pct DECIMAL(5,2) NOT NULL,
    academic_score DECIMAL(5,2) NOT NULL,
    financial_difficulty TINYINT NOT NULL, -- 1 (Low) to 5 (Severe)
    engagement_score DECIMAL(5,2) NOT NULL,
    predicted_risk_score DECIMAL(5,2),
    risk_tier ENUM('Low', 'Medium', 'High') DEFAULT 'Low',
    intervention_status VARCHAR(120) DEFAULT 'Pending',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE education_support_schemes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(180) NOT NULL,
    category ENUM('Scholarship', 'Welfare Scheme', 'Alternative Learning', 'Financial Aid', 'Educational Resource') NOT NULL,
    provider VARCHAR(160) NOT NULL,
    benefit_amount VARCHAR(120),
    eligibility TEXT NOT NULL
);

CREATE TABLE courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    trainer_id INT,
    title VARCHAR(180) NOT NULL,
    category ENUM('Technical', 'Digital', 'Communication', 'Entrepreneurship', 'Problem-Solving') NOT NULL,
    level ENUM('Beginner', 'Intermediate', 'Advanced') DEFAULT 'Beginner',
    duration VARCHAR(60),
    skills_gained TEXT NOT NULL,
    FOREIGN KEY (trainer_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    progress_pct INT DEFAULT 0,
    certified BOOLEAN DEFAULT FALSE,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
);

CREATE TABLE opportunities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employer_id INT,
    title VARCHAR(180) NOT NULL,
    organization VARCHAR(160) NOT NULL,
    opp_type ENUM('Internship', 'Apprenticeship', 'Job') NOT NULL,
    location VARCHAR(120) NOT NULL,
    stipend_or_salary VARCHAR(100),
    required_skills TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employer_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    opportunity_id INT NOT NULL,
    skill_match_pct INT DEFAULT 0,
    status ENUM('Submitted', 'Shortlisted', 'Interview', 'Selected') DEFAULT 'Submitted',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

CREATE TABLE mentorship_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    mentor_id INT,
    note TEXT NOT NULL,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (mentor_id) REFERENCES users(id) ON DELETE SET NULL
);
