import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import EMAIL_ADDRESS, EMAIL_PASSWORD, USER_NAME


def send_email(to: str, subject: str, body: str) -> str:
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        return f"Email credentials not set in .env, {USER_NAME}."
    try:
        msg = MIMEMultipart()
        msg["From"]    = EMAIL_ADDRESS
        msg["To"]      = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, to, msg.as_string())

        return f"Email sent to {to}, {USER_NAME}."
    except smtplib.SMTPAuthenticationError:
        return (
            f"Gmail authentication failed, {USER_NAME}. "
            f"Please use a Gmail App Password (not your regular password)."
        )
    except Exception as e:
        return f"Could not send email, {USER_NAME}. {e}"
