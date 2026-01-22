from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import bcrypt
import json
from werkzeug.utils import secure_filename
import os
import csv
import re
from PyPDF2 import PdfReader
from docx import Document
import smtplib
from email.mime.text import MIMEText
import spacy
import socket

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads/'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# DB connection with timeout
def get_db_connection():
    conn = sqlite3.connect('recruitment.db', timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

# SpaCy setup
nlp = spacy.load("en_core_web_sm")

# Helper functions
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def extract_email(text):
    """Extract email address from text using regex"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    return emails[0] if emails else None

def parse_file(file_path, file_type):
    """Parse different file types and extract text"""
    if file_type == 'pdf':
        reader = PdfReader(file_path)
        return ' '.join([page.extract_text() for page in reader.pages])
    elif file_type == 'csv':
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            return '\n'.join([' '.join(row) for row in reader])
    elif file_type == 'docx':
        doc = Document(file_path)
        return ' '.join([para.text for para in doc.paragraphs])
    else:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

def summarize_jd(jd_text):
    """Extract key information from Job Description"""
    doc = nlp(jd_text.lower())
    
    # Extract skills (looking for common technical skills)
    common_skills = ["python", "java", "javascript", "sql", "aws", "docker", "react", 
                     "angular", "node", "machine learning", "ai", "data science", 
                     "kubernetes", "git", "agile", "scrum"]
    skills = [skill for skill in common_skills if skill in jd_text.lower()]
    
    # Extract years of experience
    exp_pattern = r'(\d+)\s*(?:\+)?\s*years?'
    exp_match = re.search(exp_pattern, jd_text.lower())
    experience_years = int(exp_match.group(1)) if exp_match else 0
    
    # Get summary (first 2 sentences)
    summary = " ".join([sent.text for sent in doc.sents][:2])
    
    return {
        "summary": summary,
        "skills": skills if skills else ["Python"],
        "experience": experience_years,
        "qualifications": "Bachelor's Degree",
        "responsibilities": "Develop and maintain software"
    }

def extract_cv(cv_text):
    """Extract key information from CV/Resume"""
    doc = nlp(cv_text.lower())
    
    # Extract email
    email = extract_email(cv_text)
    
    # Extract skills
    common_skills = ["python", "java", "javascript", "sql", "aws", "docker", "react", 
                     "angular", "node", "machine learning", "ai", "data science", 
                     "kubernetes", "git", "agile", "scrum"]
    skills = [skill for skill in common_skills if skill in cv_text.lower()]
    
    # Extract education
    education = "Not specified"
    if "bachelor" in cv_text.lower() or "b.tech" in cv_text.lower() or "b.e" in cv_text.lower():
        education = "Bachelor's Degree"
    elif "master" in cv_text.lower() or "m.tech" in cv_text.lower():
        education = "Master's Degree"
    
    # Extract experience years
    exp_pattern = r'(\d+)\s*(?:\+)?\s*years?'
    exp_match = re.search(exp_pattern, cv_text.lower())
    experience_years = int(exp_match.group(1)) if exp_match else 0
    
    # Extract certifications
    certifications = []
    if "aws" in cv_text.lower():
        certifications.append("AWS")
    if "azure" in cv_text.lower():
        certifications.append("Azure")
    if "google cloud" in cv_text.lower() or "gcp" in cv_text.lower():
        certifications.append("GCP")
    
    return {
        "email": email,
        "skills": skills if skills else ["Python"],
        "education": education,
        "experience_years": experience_years,
        "certifications": ", ".join(certifications) if certifications else "None"
    }

def calculate_match(jd_skills, cand_skills, jd_exp, cand_exp):
    """Calculate match score between JD and candidate"""
    jd_set = set([s.lower() for s in jd_skills])
    cand_set = set([s.lower() for s in cand_skills])
    
    # Skill match calculation
    if jd_set or cand_set:
        skill_match = len(jd_set.intersection(cand_set)) / len(jd_set.union(cand_set))
    else:
        skill_match = 0
    
    # Experience match calculation
    if jd_exp > 0:
        exp_match = min(1, cand_exp / jd_exp)
    else:
        exp_match = 1
    
    # Weighted score (70% skills, 30% experience)
    final_score = (skill_match * 0.7) + (exp_match * 0.3)
    return round(final_score * 100, 2)  # Convert to percentage

def send_interview_emails(selected_candidates, date_time, smtp_settings):
    """Send interview invitation emails to selected candidates - IMPROVED VERSION"""
    success_count = 0
    failed_emails = []
    
    print("\n" + "="*60)
    print("EMAIL SENDING PROCESS")
    print("="*60)
    print(f"SMTP Server: {smtp_settings.get('server', 'NOT SET')}")
    print(f"SMTP Port: {smtp_settings.get('port', 'NOT SET')}")
    print(f"SMTP Username: {smtp_settings.get('username', 'NOT SET')}")
    print(f"Total Recipients: {len(selected_candidates)}")
    print("="*60 + "\n")
    
    for idx, candidate in enumerate(selected_candidates, 1):
        name = candidate['name']
        email = candidate['email']
        title = candidate['title']
        
        print(f"[{idx}/{len(selected_candidates)}] Processing: {name} <{email}>")
        
        # Validate email
        if not email or email == 'noemail@example.com':
            print(f"  ✗ SKIPPED - Invalid email address")
            failed_emails.append(f"{name} (no email)")
            continue
        
        # Create email message
        msg = MIMEText(
            f"Dear {name},\n\n"
            f"Congratulations! You have been shortlisted for the position of {title}.\n\n"
            f"Your interview is scheduled on {date_time}.\n\n"
            f"Please confirm your availability by replying to this email.\n\n"
            f"Best regards,\n"
            f"HR Team"
        )
        msg['Subject'] = f"Interview Invitation for {title}"
        msg['From'] = smtp_settings['username']
        msg['To'] = email
        
        # Send email with comprehensive error handling
        try:
            print(f"  → Connecting to SMTP server...")
            server = smtplib.SMTP(smtp_settings['server'], smtp_settings['port'], timeout=30)
            
            print(f"  → Starting TLS encryption...")
            server.starttls()
            
            print(f"  → Authenticating...")
            server.login(smtp_settings['username'], smtp_settings['password'])
            
            print(f"  → Sending email...")
            server.sendmail(smtp_settings['username'], email, msg.as_string())
            
            print(f"  → Closing connection...")
            server.quit()
            
            success_count += 1
            print(f"  ✓ SUCCESS - Email sent to {email}\n")
            
        except smtplib.SMTPAuthenticationError as e:
            error_msg = str(e)
            failed_emails.append(email)
            print(f"  ✗ AUTHENTICATION ERROR: {error_msg}")
            print(f"  → SOLUTION: If using Gmail:")
            print(f"     1. Enable 2-Step Verification")
            print(f"     2. Generate App Password at: https://myaccount.google.com/apppasswords")
            print(f"     3. Use App Password instead of regular password\n")
            
        except smtplib.SMTPRecipientsRefused as e:
            failed_emails.append(email)
            print(f"  ✗ RECIPIENT REFUSED: {e}")
            print(f"  → The email address may be invalid or blocked\n")
            
        except smtplib.SMTPServerDisconnected as e:
            failed_emails.append(email)
            print(f"  ✗ SERVER DISCONNECTED: {e}")
            print(f"  → Check SMTP server and port settings\n")
            
        except smtplib.SMTPException as e:
            failed_emails.append(email)
            print(f"  ✗ SMTP ERROR: {e}")
            print(f"  → General SMTP error occurred\n")
            
        except socket.timeout:
            failed_emails.append(email)
            print(f"  ✗ TIMEOUT ERROR")
            print(f"  → Connection timed out. Check network/firewall\n")
            
        except Exception as e:
            failed_emails.append(email)
            print(f"  ✗ UNEXPECTED ERROR: {type(e).__name__}: {e}\n")
    
    print("="*60)
    print(f"SUMMARY: {success_count} sent, {len(failed_emails)} failed")
    print("="*60 + "\n")
    
    return success_count, failed_emails

# Routes
@app.route('/')
def login():
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    conn = get_db_connection()
    try:
        if request.method == 'POST':
            username = request.form['username']
            email = request.form['email']
            password = hash_password(request.form['password'])
            smtp_server = request.form['smtp_server']
            smtp_port = int(request.form['smtp_port'])
            smtp_username = request.form['smtp_username']
            smtp_password = request.form['smtp_password']
            
            # Check if email already exists
            existing = conn.execute("SELECT id FROM hr_users WHERE email=?", (email,)).fetchone()
            if existing:
                flash('Email already registered. Please login.')
                return redirect(url_for('login'))
            
            conn.execute(
                "INSERT INTO hr_users (username, email, password_hash, smtp_server, smtp_port, smtp_username, smtp_password) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                (username, email, password, smtp_server, smtp_port, smtp_username, smtp_password)
            )
            conn.commit()
            flash('Signup successful! Please log in.')
            return redirect(url_for('login'))
        return render_template('signup.html')
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def do_login():
    conn = get_db_connection()
    try:
        email = request.form['email']
        password = request.form['password']
        user = conn.execute(
            "SELECT id, password_hash, smtp_server, smtp_port, smtp_username, smtp_password FROM hr_users WHERE email=?", 
            (email,)
        ).fetchone()
        
        if user and check_password(password, user['password_hash']):
            session['hr_id'] = user['id']
            session['smtp'] = {
                'server': user['smtp_server'], 
                'port': user['smtp_port'], 
                'username': user['smtp_username'], 
                'password': user['smtp_password']
            }
            return redirect(url_for('dashboard'))
        
        flash('Invalid credentials')
        return redirect(url_for('login'))
    finally:
        conn.close()

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/upload_jd', methods=['POST'])
def upload_jd():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    hr_id = session['hr_id']
    conn = get_db_connection()
    
    try:
        file = request.files['jd_file']
        threshold = float(request.form['threshold'])
        
        # Validate threshold is between 0 and 100
        if threshold < 0 or threshold > 100:
            flash('Threshold must be between 0 and 100.')
            return redirect(url_for('dashboard'))
        
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            file_type = filename.split('.')[-1].lower()
            jd_text = parse_file(file_path, file_type)
            summary_data = summarize_jd(jd_text)
            
            conn.execute(
                "INSERT INTO job_descriptions (hr_id, title, raw_text, summary, required_skills, experience_years, qualifications, responsibilities) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", 
                (hr_id, request.form['title'], jd_text, summary_data['summary'], 
                 json.dumps(summary_data['skills']), summary_data['experience'], 
                 summary_data['qualifications'], summary_data['responsibilities'])
            )
            jd_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            conn.commit()
            
            session['jd_id'] = jd_id
            session['threshold'] = threshold
            
            flash(f'Job Description uploaded successfully! Threshold set to {threshold}%')
        
        return redirect(url_for('dashboard'))
    finally:
        conn.close()

@app.route('/upload_resumes', methods=['POST'])
def upload_resumes():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    hr_id = session['hr_id']
    jd_id = session.get('jd_id')
    
    if not jd_id:
        flash('Please upload a Job Description first.')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    
    try:
        files = request.files.getlist('resume_files')
        
        # Get JD data for matching
        jd_data = conn.execute(
            "SELECT required_skills, experience_years, title FROM job_descriptions WHERE id=?", 
            (jd_id,)
        ).fetchone()
        
        if jd_data is None:
            flash('Job Description not found. Please upload it again.')
            return redirect(url_for('dashboard'))
        
        jd_skills = json.loads(jd_data['required_skills'])
        jd_exp = jd_data['experience_years']
        jd_title = jd_data['title']
        
        processed_count = 0
        
        for file in files:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            file_type = filename.split('.')[-1].lower()
            cv_text = parse_file(file_path, file_type)
            cand_data = extract_cv(cv_text)
            
            # Use extracted email or fallback to form input
            candidate_email = cand_data['email'] if cand_data['email'] else request.form.get('email', 'noemail@example.com')
            candidate_name = request.form.get('name', filename.split('.')[0])
            
            # Insert candidate
            conn.execute(
                "INSERT INTO candidates (hr_id, name, email, cv_text, extracted_skills, education, work_experience, certifications) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", 
                (hr_id, candidate_name, candidate_email, cv_text, 
                 json.dumps(cand_data['skills']), cand_data['education'], 
                 str(cand_data['experience_years']), cand_data['certifications'])
            )
            cand_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            
            # Calculate match score
            score = calculate_match(jd_skills, cand_data['skills'], jd_exp, cand_data['experience_years'])
            
            # Insert match
            conn.execute(
                "INSERT INTO matches (hr_id, jd_id, candidate_id, match_score, reasoning) VALUES (?, ?, ?, ?, ?)", 
                (hr_id, jd_id, cand_id, score, f"Skills match with {score}% compatibility")
            )
            
            # Insert history
            conn.execute(
                "INSERT INTO recruitment_history (hr_id, jd_id, candidate_id, status) VALUES (?, ?, ?, ?)", 
                (hr_id, jd_id, cand_id, 'pending')
            )
            
            processed_count += 1
        
        conn.commit()
        flash(f'{processed_count} resume(s) uploaded and analyzed successfully!')
        return redirect(url_for('matches'))
    
    finally:
        conn.close()

@app.route('/matches')
def matches():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    hr_id = session['hr_id']
    jd_id = session.get('jd_id')
    threshold = session.get('threshold', 0)  # Default to 0 to show all
    
    if not jd_id:
        flash('Please upload a Job Description first.')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    
    try:
        # Get job title
        jd_info = conn.execute("SELECT title FROM job_descriptions WHERE id=?", (jd_id,)).fetchone()
        job_title = jd_info['title'] if jd_info else "Position"
        
        # Get shortlisted candidates (above threshold)
        shortlist = conn.execute(
            """SELECT m.id, c.name, c.email, m.match_score 
               FROM matches m 
               JOIN candidates c ON m.candidate_id = c.id 
               WHERE m.jd_id=? AND m.match_score >= ? 
               ORDER BY m.match_score DESC""", 
            (jd_id, threshold)
        ).fetchall()
        
        return render_template('matches.html', shortlist=shortlist, threshold=threshold, job_title=job_title)
    
    finally:
        conn.close()

@app.route('/schedule', methods=['GET', 'POST'])
def schedule():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        selected_ids = request.form.getlist('selected')
        
        if not selected_ids:
            flash('Please select at least one candidate.')
            return redirect(url_for('matches'))
        
        session['selected_candidates'] = selected_ids
        return render_template('schedule.html')
    
    return render_template('schedule.html')

@app.route('/send_invites', methods=['POST'])
def send_invites():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    date_time = request.form['date_time']
    selected = session.get('selected_candidates', [])
    smtp = session.get('smtp')
    
    # Validate SMTP settings
    if not smtp:
        flash('SMTP settings not found. Please log in again.')
        return redirect(url_for('login'))
    
    # Validate required SMTP fields
    required_fields = ['server', 'port', 'username', 'password']
    missing_fields = [field for field in required_fields if not smtp.get(field)]
    if missing_fields:
        flash(f'Incomplete SMTP configuration. Missing: {", ".join(missing_fields)}')
        return redirect(url_for('dashboard'))
    
    if not selected:
        flash('No candidates selected.')
        return redirect(url_for('matches'))
    
    if not date_time:
        flash('Please select a date and time for the interview.')
        return redirect(url_for('schedule'))
    
    conn = get_db_connection()
    
    try:
        selected_candidates = []
        
        for match_id in selected:
            data = conn.execute(
                """SELECT c.name, c.email, jd.title 
                   FROM matches m 
                   JOIN candidates c ON m.candidate_id = c.id 
                   JOIN job_descriptions jd ON m.jd_id = jd.id 
                   WHERE m.id=?""", 
                (match_id,)
            ).fetchone()
            
            if data:
                # Validate email
                if not data['email'] or data['email'] == 'noemail@example.com':
                    flash(f"Warning: No valid email for {data['name']}. Skipping.")
                    continue
                
                selected_candidates.append({
                    'name': data['name'], 
                    'email': data['email'], 
                    'title': data['title']
                })
                
                # Insert interview record
                conn.execute(
                    "INSERT INTO interviews (hr_id, match_id, proposed_dates, format, email_sent) VALUES (?, ?, ?, ?, ?)", 
                    (session['hr_id'], match_id, json.dumps([date_time]), 'Virtual', True)
                )
                
                # Update recruitment history
                conn.execute(
                    "UPDATE recruitment_history SET status='selected' WHERE candidate_id=(SELECT candidate_id FROM matches WHERE id=?)", 
                    (match_id,)
                )
        
        conn.commit()
        
        if not selected_candidates:
            flash('No valid candidates with email addresses to send invitations.')
            return redirect(url_for('matches'))
        
        # Send emails
        success_count, failed_emails = send_interview_emails(selected_candidates, date_time, smtp)
        
        if success_count > 0:
            flash(f'Successfully sent {success_count} interview invitation(s)!')
        
        if failed_emails:
            flash(f'Failed to send emails to: {", ".join(failed_emails)}. Check console for details.')
        
        if success_count == 0:
            flash('All email attempts failed. Please check console logs and verify SMTP settings.')
        
        return redirect(url_for('interviews'))
    
    except Exception as e:
        print(f"\nUnexpected error in send_invites: {e}")
        flash(f'An error occurred: {str(e)}')
        return redirect(url_for('matches'))
    
    finally:
        conn.close()

@app.route('/interviews')
def interviews():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    hr_id = session['hr_id']
    conn = get_db_connection()
    
    try:
        sent = conn.execute(
            """SELECT c.name, c.email, i.proposed_dates, jd.title 
               FROM interviews i 
               JOIN matches m ON i.match_id = m.id 
               JOIN candidates c ON m.candidate_id = c.id 
               JOIN job_descriptions jd ON m.jd_id = jd.id
               WHERE i.hr_id=? AND i.email_sent=1
               ORDER BY i.id DESC""", 
            (hr_id,)
        ).fetchall()
        
        return render_template('interviews.html', sent=sent)
    
    finally:
        conn.close()

@app.route('/history', methods=['GET', 'POST'])
def history():
    if 'hr_id' not in session:
        return redirect(url_for('login'))
    
    hr_id = session['hr_id']
    filter_by = request.form.get('filter', 'default') if request.method == 'POST' else 'default'
    
    conn = get_db_connection()
    
    try:
        query = """SELECT rh.date_processed, c.name, c.email, rh.status, jd.title 
                   FROM recruitment_history rh 
                   JOIN candidates c ON rh.candidate_id = c.id 
                   JOIN job_descriptions jd ON rh.jd_id = jd.id
                   WHERE rh.hr_id=?"""
        
        if filter_by == 'selected':
            query += " AND rh.status='selected'"
        elif filter_by == 'rejected':
            query += " AND rh.status='rejected'"
        
        query += " ORDER BY rh.date_processed DESC"
        
        history_data = conn.execute(query, (hr_id,)).fetchall()
        
        return render_template('history.html', history=history_data, filter_by=filter_by)
    
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)