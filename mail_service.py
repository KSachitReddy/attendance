import smtplib
from email.mime.text import MIMEText


EMAIL = "tonystarkmark311@gmail.com"
PASSWORD = "squt hzfa uvft pwpo"

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


def send_email(to_email, subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL
        msg["To"] = to_email

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL, PASSWORD)

        server.send_message(msg)
        server.quit()

        print(f"Email sent to {to_email}")

    except Exception as e:
        print("Email error:", e)
