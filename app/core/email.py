# app/core/email.py

import smtplib
from email.mime.text import MIMEText
import os


EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = os.getenv("EMAIL_PORT")
EMAIL_USERNAME = os.getenv("EMAIL_USERNAME")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM")


def send_email(to: str, subject: str, message: str):
    try:
        msg = MIMEText(message, "html")
        msg["Subject"] = subject
        msg["From"] = EMAIL_FROM
        msg["To"] = to

        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()  # secure
        server.login(EMAIL_USERNAME, EMAIL_PASSWORD)

        server.sendmail(EMAIL_FROM, to, msg.as_string())
        server.quit()

        return True

    except Exception as e:
        print("EMAIL ERROR:", e)
        return False
    