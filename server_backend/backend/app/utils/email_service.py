import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

class EmailService:
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_pass = os.getenv("SMTP_PASSWORD")

    def send_reviewer_activation_email(self, email: str, activation_token: str, temp_password: str):
        """Send activation email to new reviewer"""
        subject = "Activate Your Reviewer Account"
        activation_link = f"https://yourdomain.com/reviewer/activate?token={activation_token}"

        body = f"""
        Hello,

        Your reviewer account has been created for the Deepfake Shield platform.

        Please activate your account by clicking the link below:
        {activation_link}

        Your temporary password is: {temp_password}

        After activation, you will be required to change your password.

        Best regards,
        Deepfake Shield Admin
        """

        return self._send_email(email, subject, body)

    def send_otp_email(self, email: str, otp: str):
        """Send OTP verification email"""
        subject = "Your OTP Verification Code"

        body = f"""
        Hello,

        Your OTP verification code is: {otp}

        This code will expire in 5 minutes.

        If you did not request this code, please ignore this email.

        Best regards,
        Deepfake Shield Team
        """

        return self._send_email(email, subject, body)

    def _send_email(self, to_email: str, subject: str, body: str):
        """Send email using SMTP"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_user
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            # Create SMTP session
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_pass)

            # Send email
            text = msg.as_string()
            server.sendmail(self.smtp_user, to_email, text)
            server.quit()

            print(f"✅ Email sent successfully to {to_email}")
            return True

        except Exception as e:
            print(f"❌ Failed to send email to {to_email}: {e}")
            return False

# Global email service instance
email_service = EmailService()