-- =========================================================
-- SkillBridge database schema + seed data
-- Run with:  mysql -u root -p < schema.sql
-- =========================================================

CREATE DATABASE IF NOT EXISTS skillbridge
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE skillbridge;

-- ================= USERS =================

CREATE TABLE IF NOT EXISTS users (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    name              VARCHAR(120) NOT NULL,
    email             VARCHAR(160) NOT NULL UNIQUE,
    password_hash     VARCHAR(255) NOT NULL,
    phone             VARCHAR(30)  DEFAULT NULL,
    location          VARCHAR(120) DEFAULT NULL,
    college           VARCHAR(160) DEFAULT NULL,
    department        VARCHAR(120) DEFAULT NULL,
    year              VARCHAR(20)  DEFAULT NULL,
    graduation_year   VARCHAR(10)  DEFAULT NULL,
    skill_level       ENUM('Beginner', 'Intermediate', 'Advanced') DEFAULT 'Beginner',
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ================= SKILLS =================

CREATE TABLE IF NOT EXISTS skills (
    id     INT AUTO_INCREMENT PRIMARY KEY,
    name   VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS student_skills (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    skill_id   INT NOT NULL,
    FOREIGN KEY (user_id)  REFERENCES users(id)  ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_user_skill (user_id, skill_id)
) ENGINE=InnoDB;

-- ================= DOMAINS =================

CREATE TABLE IF NOT EXISTS domains (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    icon          VARCHAR(10)  DEFAULT '🚀',
    interest_tag  VARCHAR(30)  DEFAULT NULL,
    description   TEXT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS domain_skills (
    domain_id  INT NOT NULL,
    skill_id   INT NOT NULL,
    PRIMARY KEY (domain_id, skill_id),
    FOREIGN KEY (domain_id) REFERENCES domains(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)  REFERENCES skills(id)  ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS user_domain_results (
    user_id        INT PRIMARY KEY,
    domain_id      INT NOT NULL,
    match_percent  INT NOT NULL,
    updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)   REFERENCES users(id)   ON DELETE CASCADE,
    FOREIGN KEY (domain_id) REFERENCES domains(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ================= OPPORTUNITIES =================

CREATE TABLE IF NOT EXISTS opportunities (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    company_name  VARCHAR(120) NOT NULL,
    title         VARCHAR(160) NOT NULL,
    type          ENUM('internship', 'project', 'job') NOT NULL DEFAULT 'internship',
    location      VARCHAR(120) DEFAULT 'Remote',
    description   TEXT,
    is_active     TINYINT(1) DEFAULT 1,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS opportunity_skills (
    opportunity_id  INT NOT NULL,
    skill_id        INT NOT NULL,
    PRIMARY KEY (opportunity_id, skill_id),
    FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)       REFERENCES skills(id)        ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS applications (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    opportunity_id  INT NOT NULL,
    applied_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)        REFERENCES users(id)         ON DELETE CASCADE,
    FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_application (user_id, opportunity_id)
) ENGINE=InnoDB;


-- =========================================================
-- SEED DATA
-- =========================================================

INSERT IGNORE INTO skills (name) VALUES
    ('HTML'), ('CSS'), ('JavaScript'), ('React'), ('Node.js'),
    ('Python'), ('SQL'), ('Flask'), ('Django'), ('Java'),
    ('C++'), ('Figma'), ('UI Design'), ('Machine Learning'),
    ('Data Analysis'), ('Deep Learning'), ('MongoDB'), ('Git'),
    ('REST APIs'), ('Excel'), ('Power BI'), ('TensorFlow'),
    ('Cloud Computing'), ('Communication');

-- ---- Domains ----

INSERT INTO domains (name, icon, interest_tag, description) VALUES
    ('Web Development', '💻', 'development',
     'Your selected skills show a strong connection with Web Development. This domain is a great fit for building websites and web applications.'),
    ('Artificial Intelligence', '🤖', 'ai',
     'Your skills align well with Artificial Intelligence and Machine Learning, a field focused on building intelligent, data-driven systems.'),
    ('Data Analytics', '📊', 'data',
     'Your skills suggest a strong fit for Data Analytics, turning raw data into insights that drive decisions.'),
    ('UI / UX Design', '🎨', 'design',
     'Your skills point towards UI/UX Design, crafting intuitive and engaging digital experiences.');

INSERT INTO domain_skills (domain_id, skill_id)
SELECT d.id, s.id FROM domains d, skills s
WHERE d.name = 'Web Development' AND s.name IN ('HTML', 'CSS', 'JavaScript', 'React', 'Node.js', 'Git');

INSERT INTO domain_skills (domain_id, skill_id)
SELECT d.id, s.id FROM domains d, skills s
WHERE d.name = 'Artificial Intelligence' AND s.name IN ('Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'Data Analysis');

INSERT INTO domain_skills (domain_id, skill_id)
SELECT d.id, s.id FROM domains d, skills s
WHERE d.name = 'Data Analytics' AND s.name IN ('SQL', 'Python', 'Data Analysis', 'Excel', 'Power BI');

INSERT INTO domain_skills (domain_id, skill_id)
SELECT d.id, s.id FROM domains d, skills s
WHERE d.name = 'UI / UX Design' AND s.name IN ('Figma', 'UI Design', 'HTML', 'CSS', 'Communication');

-- ---- Opportunities ----

INSERT INTO opportunities (company_name, title, type, location, description) VALUES
    ('ABC Technologies', 'Frontend Developer Intern', 'internship', 'Chennai, India',
     'Work with our product team to build responsive, accessible interfaces using modern frontend tooling.'),
    ('TechNova Solutions', 'Python Developer Intern', 'internship', 'Remote',
     'Build and maintain backend services and APIs using Python, Flask and SQL databases.'),
    ('Innovate Labs', 'UI/UX Design Project', 'project', 'Bengaluru, India',
     'Design user flows and high-fidelity mockups for a new mobile application in Figma.'),
    ('DataSphere Analytics', 'Data Analyst Intern', 'internship', 'Hyderabad, India',
     'Analyze business datasets, build dashboards and present insights using SQL, Excel and Power BI.'),
    ('NextGen AI', 'Machine Learning Intern', 'internship', 'Remote',
     'Train and evaluate machine learning models for real-world business use cases using Python and TensorFlow.'),
    ('CloudWorks Inc.', 'Full Stack Developer', 'job', 'Pune, India',
     'Own features end-to-end across a React frontend and Node.js/Flask backend.'),
    ('BrightPath Startups', 'Product Design Intern', 'project', 'Remote',
     'Collaborate with founders to design and prototype new product features.'),
    ('Quantify Systems', 'Data Science Project', 'project', 'Remote',
     'Explore a real dataset end-to-end: cleaning, analysis, modelling and visualisation.');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Frontend Developer Intern' AND s.name IN ('HTML', 'CSS', 'JavaScript', 'React');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Python Developer Intern' AND s.name IN ('Python', 'SQL', 'Flask', 'REST APIs');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'UI/UX Design Project' AND s.name IN ('Figma', 'UI Design', 'Communication');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Data Analyst Intern' AND s.name IN ('SQL', 'Excel', 'Power BI', 'Data Analysis');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Machine Learning Intern' AND s.name IN ('Python', 'Machine Learning', 'TensorFlow', 'Data Analysis');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Full Stack Developer' AND s.name IN ('React', 'Node.js', 'JavaScript', 'Flask', 'SQL', 'Git');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Product Design Intern' AND s.name IN ('Figma', 'UI Design', 'Communication');

INSERT INTO opportunity_skills (opportunity_id, skill_id)
SELECT o.id, s.id FROM opportunities o, skills s
WHERE o.title = 'Data Science Project' AND s.name IN ('Python', 'SQL', 'Data Analysis', 'Machine Learning');
