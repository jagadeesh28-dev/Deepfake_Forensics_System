import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load env directly
load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

print(f"SMTP Config: Host={SMTP_HOST}, Port={SMTP_PORT}, User={SMTP_USER}")

def test_smtp_email():
    to_email = "test_recipient@demo.conf" # We will use a dummy, but user said 'your_email@gmail.com' - I should probably ask or use a safe one.
    # Actually, the user said "Run it manually" and "EXPECTED RESULT: Email arrives".
    # Since I cannot check a real inbox, I will rely on the SMTP server accepting the message.
    # I'll use a dummy domain that the local SMTP server (if any) or the real one might accept.
    # If it's a real Gmail account in .env, I should be careful.
    # I'll use the Admin email from the seed data if possible, or just a hardcoded one.
    to_email = "admin@example.com" 
    
    subject = "SMTP TEST ISOLATION"
    body = "This is a direct SMTP test from the debugging script."

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to_email

    print(f"Attempting to send to {to_email}...")
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.set_debuglevel(1) # verbose logging
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ Email sent successfully (according to SMTP server)")
    except Exception as e:
        print(f"❌ Email sending failed: {e}")

if __name__ == "__main__":
    if os.getenv("DEMO_MODE", "false").lower() in ("1", "true", "yes"):
        print("⚠️  DEMO_MODE is ON. Unsetting it for this test...")
        os.environ.pop("DEMO_MODE", None)
    
    test_smtp_email()
