"""
Complete Email Diagnostic Tool for Recruitment AI
This will test everything and tell you exactly what's wrong
Usage: python diagnose_email.py
"""
import sqlite3
import smtplib
from email.mime.text import MIMEText

print("=" * 80)
print("RECRUITMENT AI - COMPLETE EMAIL DIAGNOSTIC")
print("=" * 80)

# Step 1: Check Database
print("\n[STEP 1] CHECKING DATABASE...")
print("-" * 80)

try:
    conn = sqlite3.connect('recruitment.db')
    cursor = conn.cursor()
    
    # Check HR users
    cursor.execute("SELECT COUNT(*) FROM hr_users")
    hr_count = cursor.fetchone()[0]
    print(f"✓ HR Users found: {hr_count}")
    
    if hr_count == 0:
        print("✗ ERROR: No HR users registered!")
        print("  → Please signup first at http://127.0.0.1:5000/signup")
        exit()
    
    # Get SMTP settings
    cursor.execute("""
        SELECT id, username, email, smtp_server, smtp_port, smtp_username, smtp_password 
        FROM hr_users 
        ORDER BY id DESC 
        LIMIT 1
    """)
    hr_user = cursor.fetchone()
    
    if hr_user:
        hr_id, username, email, smtp_server, smtp_port, smtp_username, smtp_password = hr_user
        print(f"✓ Latest HR User: {username} ({email})")
        print(f"  SMTP Server: {smtp_server}")
        print(f"  SMTP Port: {smtp_port}")
        print(f"  SMTP Username: {smtp_username}")
        print(f"  SMTP Password: {'*' * len(smtp_password) if smtp_password else 'NOT SET'}")
        
        if not smtp_server or not smtp_port or not smtp_username or not smtp_password:
            print("\n✗ ERROR: Incomplete SMTP settings!")
            print("  → Please signup again with complete SMTP information")
            exit()
    
    # Check candidates
    cursor.execute("SELECT COUNT(*) FROM candidates")
    cand_count = cursor.fetchone()[0]
    print(f"\n✓ Total Candidates: {cand_count}")
    
    if cand_count == 0:
        print("✗ WARNING: No candidates uploaded yet!")
        print("  → Upload resumes in the dashboard")
    else:
        # Check candidate emails
        cursor.execute("""
            SELECT id, name, email 
            FROM candidates 
            ORDER BY id DESC 
            LIMIT 5
        """)
        candidates = cursor.fetchall()
        
        print("\nRecent Candidates:")
        valid_emails = 0
        invalid_emails = 0
        
        for cand_id, name, cand_email in candidates:
            if cand_email and cand_email != 'noemail@example.com':
                print(f"  ✓ ID {cand_id}: {name} - {cand_email}")
                valid_emails += 1
            else:
                print(f"  ✗ ID {cand_id}: {name} - NO EMAIL!")
                invalid_emails += 1
        
        print(f"\nEmail Status: {valid_emails} valid, {invalid_emails} invalid")
        
        if invalid_emails > 0:
            print("\n⚠ WARNING: Some candidates have missing emails!")
            print("  Solutions:")
            print("  1. Make sure resume files contain email addresses")
            print("  2. Enter email manually when uploading resumes")
            print("  3. Update database manually:")
            print("     sqlite3 recruitment.db")
            print("     UPDATE candidates SET email='user@example.com' WHERE id=X;")
    
    conn.close()
    
except sqlite3.Error as e:
    print(f"✗ Database Error: {e}")
    print("  → Run: python db_init.py")
    exit()

# Step 2: Test SMTP Connection
print("\n" + "=" * 80)
print("[STEP 2] TESTING SMTP CONNECTION...")
print("-" * 80)

# Ask for test recipient
test_recipient = input("\nEnter YOUR email address to receive test email: ").strip()

if not test_recipient or '@' not in test_recipient:
    print("✗ Invalid email address!")
    exit()

print(f"\nAttempting to send test email to: {test_recipient}")
print("-" * 80)

try:
    # Create test message
    msg = MIMEText(
        f"This is a test email from Recruitment AI.\n\n"
        f"HR User: {username}\n"
        f"SMTP Server: {smtp_server}:{smtp_port}\n\n"
        f"If you received this, your email configuration is WORKING CORRECTLY!"
    )
    msg['Subject'] = "✓ Test Email - Recruitment AI System"
    msg['From'] = smtp_username
    msg['To'] = test_recipient
    
    # Test connection
    print(f"\n1. Connecting to {smtp_server}:{smtp_port}...")
    server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
    print("   ✓ Connected")
    
    print("\n2. Starting TLS encryption...")
    server.starttls()
    print("   ✓ TLS enabled")
    
    print("\n3. Authenticating with credentials...")
    server.login(smtp_username, smtp_password)
    print("   ✓ Authentication successful")
    
    print("\n4. Sending test email...")
    server.sendmail(smtp_username, test_recipient, msg.as_string())
    print("   ✓ Email sent")
    
    print("\n5. Closing connection...")
    server.quit()
    print("   ✓ Connection closed")
    
    print("\n" + "=" * 80)
    print("✓✓✓ SUCCESS! EMAIL SYSTEM IS WORKING! ✓✓✓")
    print("=" * 80)
    print(f"\nCheck your inbox at {test_recipient}")
    print("(Also check spam/junk folder)")
    print("\nYour SMTP configuration is correct!")
    print("\nPossible reasons emails aren't reaching candidates:")
    print("  1. Candidates don't have valid email addresses in database")
    print("  2. Emails going to their spam folder")
    print("  3. Candidate email addresses are typos/invalid")
    print("\nNext steps:")
    print("  → Run: python check_db.py")
    print("  → Verify candidate email addresses are correct")
    print("  → Ask candidates to check spam folder")
    
except smtplib.SMTPAuthenticationError as e:
    print("\n" + "=" * 80)
    print("✗✗✗ AUTHENTICATION FAILED ✗✗✗")
    print("=" * 80)
    print(f"\nError Details: {e}")
    print("\n" + "🔧 " * 40)
    print("\nFOR GMAIL USERS - THIS IS THE MOST COMMON ISSUE:")
    print("-" * 80)
    print("\nYou CANNOT use your regular Gmail password!")
    print("You MUST create an App Password:\n")
    print("Step 1: Go to https://myaccount.google.com/security")
    print("Step 2: Enable '2-Step Verification' (required)")
    print("Step 3: Go to https://myaccount.google.com/apppasswords")
    print("Step 4: Select 'Mail' and 'Other (Custom name)'")
    print("Step 5: Enter 'Recruitment AI' as the name")
    print("Step 6: Click 'Generate'")
    print("Step 7: Copy the 16-character password (e.g., 'abcd efgh ijkl mnop')")
    print("Step 8: Use THIS password when you sign up (not your regular password)")
    print("\nThen:")
    print("  1. Logout from your app")
    print("  2. Signup again with the App Password")
    print("  3. Run this diagnostic again")
    print("\n" + "🔧 " * 40)
    print("\nFOR OTHER EMAIL PROVIDERS:")
    print("-" * 80)
    print("Outlook/Hotmail:")
    print("  - Use: smtp.office365.com port 587")
    print("  - May need to enable SMTP in account settings")
    print("\nYahoo:")
    print("  - Use: smtp.mail.yahoo.com port 587")
    print("  - Generate app password at: https://login.yahoo.com/account/security")
    print("\niCloud:")
    print("  - Use: smtp.mail.me.com port 587")
    print("  - Generate app-specific password in Apple ID settings")
    
except smtplib.SMTPRecipientsRefused as e:
    print("\n✗ ERROR: Recipient email refused")
    print(f"Details: {e}")
    print("\nThe email address may be invalid or blocked")
    
except smtplib.SMTPServerDisconnected as e:
    print("\n✗ ERROR: Server disconnected")
    print(f"Details: {e}")
    print("\nPossible issues:")
    print("  - Wrong SMTP server or port")
    print("  - Network/firewall blocking connection")
    print("  - Try port 465 with SSL instead")
    
except ConnectionRefusedError:
    print("\n✗ ERROR: Connection refused")
    print("\nPossible issues:")
    print("  - Wrong port number (try 587 or 465)")
    print("  - Firewall blocking SMTP")
    print("  - SMTP server address incorrect")
    
except Exception as e:
    print("\n✗ UNEXPECTED ERROR")
    print(f"Error Type: {type(e).__name__}")
    print(f"Error Message: {e}")
    print("\nCommon solutions:")
    print("  - Check internet connection")
    print("  - Verify SMTP server and port")
    print("  - Try different SMTP port (587 or 465)")

# Summary
print("\n" + "=" * 80)
print("DIAGNOSTIC COMPLETE")
print("=" * 80)
print("\nIMPORTANT:")
print("If the test email was sent successfully BUT candidates aren't receiving emails,")
print("the problem is with the CANDIDATE EMAIL ADDRESSES in your database.")
print("\nRun: python check_db.py to verify candidate emails")
print("\nOr check manually:")
print("  sqlite3 recruitment.db")
print("  SELECT id, name, email FROM candidates;")

input("\n\nPress Enter to exit...")