"""
Standalone Email Configuration Tester
Run this file to test your SMTP settings before using the main application
Usage: python test_email.py
"""
import smtplib
from email.mime.text import MIMEText

def test_smtp():
    print("=" * 60)
    print("SMTP EMAIL CONFIGURATION TEST")
    print("=" * 60)
    
    # Get user input
    print("\nEnter your SMTP details:")
    smtp_server = input("SMTP Server (e.g., smtp.gmail.com): ").strip()
    smtp_port = input("SMTP Port (587 for TLS, 465 for SSL): ").strip()
    smtp_username = input("SMTP Username (your email): ").strip()
    smtp_password = input("SMTP Password (or App Password): ").strip()
    test_recipient = input("Test recipient email: ").strip()
    
    print("\n" + "=" * 60)
    print("TESTING CONNECTION...")
    print("=" * 60 + "\n")
    
    try:
        # Convert port to integer
        smtp_port = int(smtp_port)
        
        # Create test message
        msg = MIMEText("This is a test email from your Recruitment AI system.\n\nIf you received this, your SMTP configuration is working correctly!")
        msg['Subject'] = "Test Email - Recruitment AI System"
        msg['From'] = smtp_username
        msg['To'] = test_recipient
        
        # Connect and send
        print(f"1. Connecting to {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
        
        print("2. Starting TLS encryption...")
        server.starttls()
        
        print("3. Logging in...")
        server.login(smtp_username, smtp_password)
        
        print("4. Sending test email...")
        server.sendmail(smtp_username, test_recipient, msg.as_string())
        
        print("5. Closing connection...")
        server.quit()
        
        print("\n" + "=" * 60)
        print("✓✓✓ SUCCESS! ✓✓✓")
        print("=" * 60)
        print(f"\nTest email sent successfully to {test_recipient}")
        print("Check your inbox (and spam folder) for the test email.")
        print("\nYour SMTP configuration is working correctly!")
        print("You can now use these settings in your Recruitment AI application.")
        
    except smtplib.SMTPAuthenticationError as e:
        print("\n" + "=" * 60)
        print("✗✗✗ AUTHENTICATION FAILED ✗✗✗")
        print("=" * 60)
        print(f"\nError: {e}")
        print("\n🔧 SOLUTIONS:")
        print("\nFor Gmail users:")
        print("  1. Enable 2-Step Verification in your Google Account")
        print("  2. Go to: https://myaccount.google.com/apppasswords")
        print("  3. Generate an 'App Password' for 'Mail'")
        print("  4. Use that 16-character password instead of your regular password")
        print("\nFor other email providers:")
        print("  - Check if you need to enable 'Less secure apps'")
        print("  - Verify your username and password are correct")
        print("  - Check if 2FA is enabled and you need an app password")
        
    except smtplib.SMTPException as e:
        print("\n" + "=" * 60)
        print("✗✗✗ SMTP ERROR ✗✗✗")
        print("=" * 60)
        print(f"\nError: {e}")
        print("\n🔧 POSSIBLE ISSUES:")
        print("  - Incorrect SMTP server address")
        print("  - Wrong port number (try 587 for TLS or 465 for SSL)")
        print("  - Firewall blocking the connection")
        print("  - ISP blocking SMTP traffic")
        
    except ValueError:
        print("\n✗ ERROR: Invalid port number. Please enter a number (587 or 465)")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("✗✗✗ UNEXPECTED ERROR ✗✗✗")
        print("=" * 60)
        print(f"\nError Type: {type(e).__name__}")
        print(f"Error Message: {e}")
        print("\n🔧 SUGGESTIONS:")
        print("  - Check your internet connection")
        print("  - Verify all details are entered correctly")
        print("  - Try again in a few minutes")

if __name__ == "__main__":
    test_smtp()
    input("\n\nPress Enter to exit...")