import os
import pytest
from dotenv import load_dotenv
from services.email_reader import GmailIMAPReader

load_dotenv()


@pytest.mark.skipif(
    not os.getenv("GMAIL_EMAIL") or not os.getenv("GMAIL_PASSWORD"),
    reason="GMAIL_EMAIL and GMAIL_PASSWORD must be set in .env file"
)
def test_email_reader():
    """Test email reader connection and fetching emails"""
    try:
        with GmailIMAPReader() as reader:
            emails = reader.fetch_unseen_emails(limit=5)
            
            print(f"\n{'='*60}")
            print(f"[OK] Successfully fetched {len(emails)} email(s)")
            print(f"{'='*60}\n")
            
            # Check structure of returned emails and print them
            for i, email_data in enumerate(emails, 1):
                assert "from_email" in email_data
                assert "subject" in email_data
                assert "body" in email_data
                assert "uid" in email_data
                assert email_data["from_email"] is not None
                assert email_data["subject"] is not None
                assert email_data["body"] is not None
                assert email_data["uid"] is not None
                
                # Print email details (handle unicode encoding issues)
                print(f"Email #{i}")
                print(f"  From: {email_data['from_email']}")
                try:
                    print(f"  Subject: {email_data['subject']}")
                except UnicodeEncodeError:
                    print(f"  Subject: {email_data['subject'].encode('ascii', errors='ignore').decode()}")
                try:
                    body_preview = email_data['body'][:200] + "..." if len(email_data['body']) > 200 else email_data['body']
                    print(f"  Body: {body_preview}")
                except UnicodeEncodeError:
                    print(f"  Body: {email_data['body'][:200].encode('ascii', errors='ignore').decode()}...")
                print(f"  UID: {email_data['uid']}")
                print(f"{'-'*60}\n")
            
    except ValueError as e:
        if "App Password" in str(e):
            pytest.skip(f"Skipping test: {e}")
        raise