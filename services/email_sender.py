import smtplib
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os 


load_dotenv()

def send_email(recipient_email: str, subject: str, body: str):
    sender = os.getenv('GMAIL_EMAIL')
    password = os.getenv('GMAIL_PASSWORD')

    if not sender or not password:
        print("Error: GMAIL_EMAIL or GMAIL_PASSWORD not set in .env")
        return False

    # Create message
    message = MIMEMultipart()
    message['From'] = sender
    message['To'] = recipient_email
    message['Subject'] = subject
    message.attach(MIMEText(body, 'plain'))

    try:
        # Connect to Gmail SMTP server
        session = smtplib.SMTP('smtp.gmail.com', 587)
        session.starttls()  # Secure the connection
        session.login(sender, password)
        session.sendmail(sender, recipient_email, message.as_string())
        session.quit()
        print(f"Email sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False