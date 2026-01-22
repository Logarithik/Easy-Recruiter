import sqlite3

conn = sqlite3.connect('recruitment.db')
cursor = conn.cursor()

# Create HR users table
cursor.execute('''
CREATE TABLE IF NOT EXISTS hr_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    smtp_server TEXT NOT NULL,
    smtp_port INTEGER NOT NULL,
    smtp_username TEXT NOT NULL,
    smtp_password TEXT NOT NULL
)
''')

# Create job descriptions table
cursor.execute('''
CREATE TABLE IF NOT EXISTS job_descriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hr_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    summary TEXT,
    required_skills TEXT,
    experience_years INTEGER,
    qualifications TEXT,
    responsibilities TEXT,
    FOREIGN KEY (hr_id) REFERENCES hr_users (id)
)
''')

# Create candidates table
cursor.execute('''
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hr_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    cv_text TEXT NOT NULL,
    extracted_skills TEXT,
    education TEXT,
    work_experience TEXT,
    certifications TEXT,
    FOREIGN KEY (hr_id) REFERENCES hr_users (id)
)
''')

# Create matches table
cursor.execute('''
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hr_id INTEGER NOT NULL,
    jd_id INTEGER NOT NULL,
    candidate_id INTEGER NOT NULL,
    match_score REAL NOT NULL,
    reasoning TEXT,
    FOREIGN KEY (hr_id) REFERENCES hr_users (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
)
''')

# Create interviews table
cursor.execute('''
CREATE TABLE IF NOT EXISTS interviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hr_id INTEGER NOT NULL,
    match_id INTEGER NOT NULL,
    proposed_dates TEXT,
    format TEXT,
    email_sent BOOLEAN DEFAULT 0,
    FOREIGN KEY (hr_id) REFERENCES hr_users (id),
    FOREIGN KEY (match_id) REFERENCES matches (id)
)
''')

# Create recruitment history table
cursor.execute('''
CREATE TABLE IF NOT EXISTS recruitment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hr_id INTEGER NOT NULL,
    jd_id INTEGER NOT NULL,
    candidate_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    date_processed DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hr_id) REFERENCES hr_users (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
)
''')

conn.commit()
conn.close()
print("Database initialized successfully!")