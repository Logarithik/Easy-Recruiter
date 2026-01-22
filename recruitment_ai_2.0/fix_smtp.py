"""
Fix SMTP Server Typo in Database
This will correct 'smyp@gmail.com' to 'smtp.gmail.com'
Usage: python fix_smtp.py
"""
import sqlite3

print("=" * 70)
print("FIXING SMTP SERVER TYPO")
print("=" * 70)

conn = sqlite3.connect('recruitment.db')
cursor = conn.cursor()

# Show current settings
print("\nCurrent SMTP settings:")
cursor.execute("SELECT id, username, smtp_server, smtp_port FROM hr_users")
users = cursor.fetchall()

for user_id, username, server, port in users:
    print(f"  User ID {user_id}: {username}")
    print(f"    Current: {server}:{port}")
    
    if 'smyp' in server.lower():
        print(f"    ✗ FOUND TYPO: 'smyp' should be 'smtp'")
        
        # Fix the typo
        corrected = server.replace('smyp', 'smtp').replace('SMYP', 'SMTP')
        cursor.execute("UPDATE hr_users SET smtp_server = ? WHERE id = ?", (corrected, user_id))
        print(f"    ✓ FIXED TO: {corrected}:{port}")
    else:
        print(f"    ✓ Server looks correct")

conn.commit()
conn.close()

print("\n" + "=" * 70)
print("SMTP SETTINGS UPDATED!")
print("=" * 70)
print("\nCommon SMTP servers:")
print("  Gmail:        smtp.gmail.com         (port 587)")
print("  Outlook:      smtp.office365.com     (port 587)")
print("  Yahoo:        smtp.mail.yahoo.com    (port 587)")
print("  iCloud:       smtp.mail.me.com       (port 587)")
print("\nNext steps:")
print("  1. Logout from your application")
print("  2. Login again")
print("  3. Run: python diagnose_email.py")

input("\nPress Enter to exit...")