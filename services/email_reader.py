"""
Simple Gmail IMAP Email Reader
"""
import imaplib
import email
from email.header import decode_header
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class GmailIMAPReader:
    """Simple Gmail IMAP reader"""
    
    def __init__(self):
        self.email_address = os.getenv("GMAIL_EMAIL")
        self.password = os.getenv("GMAIL_PASSWORD")
        self.imap: Optional[imaplib.IMAP4_SSL] = None
        
        if not self.email_address or not self.password:
            raise ValueError("GMAIL_EMAIL and GMAIL_PASSWORD must be set in .env file")
    
    def connect(self):
        """Connect to Gmail"""
        if not self.email_address or not self.password:
            raise ValueError("Email and password must be set")

        try:
            self.imap = imaplib.IMAP4_SSL("imap.gmail.com", 993)
            self.imap.login(self.email_address, self.password)
            self.imap.select("INBOX")
            print(f"[OK] Connected to {self.email_address}")
        except imaplib.IMAP4.error as e:
            if "Application-specific password required" in str(e) or "185833" in str(e):
                raise ValueError(
                    "Gmail requires an App Password, not your regular password!\n"
                    "Steps to create one:\n"
                    "1. Go to: https://myaccount.google.com/apppasswords\n"
                    "2. Enable 2-Step Verification if not already enabled\n"
                    "3. Generate an App Password for 'Mail'\n"
                    "4. Use that 16-character password in your GMAIL_PASSWORD .env variable"
                ) from e
            raise
    
    def disconnect(self):
        """Close connection"""
        if self.imap:
            self.imap.close()
            self.imap.logout()
    
    def fetch_unseen_emails(self, limit=None):
        """Fetch unseen emails"""
        if not self.imap:
            raise RuntimeError("Not connected. Call connect() first.")

        # Search for unseen emails
        _, messages = self.imap.search(None, "UNSEEN")
        email_ids = messages[0].split()
        
        if not email_ids:
            return []
        
        # Apply limit
        if limit:
            email_ids = email_ids[-limit:]
        
        emails = []
        for uid in email_ids:
            # Fetch email
            _, msg_data = self.imap.fetch(uid, "(RFC822)")

            if not msg_data or not msg_data[0]:
                continue

            # Parse email
            raw_email = msg_data[0][1]
            if not isinstance(raw_email, bytes):
                continue
            msg = email.message_from_bytes(raw_email)
            
            # Get subject (handle encoding properly)
            subject = decode_header(msg.get("Subject", ""))
            if subject:
                subject_parts = []
                for part, encoding in subject:
                    if isinstance(part, bytes):
                        try:
                            subject_parts.append(part.decode(encoding or 'utf-8'))
                        except (UnicodeDecodeError, LookupError):
                            try:
                                subject_parts.append(part.decode('utf-8', errors='replace'))
                            except Exception:
                                subject_parts.append(part.decode('latin-1', errors='replace'))
                    else:
                        subject_parts.append(str(part))
                subject = "".join(subject_parts)
            else:
                subject = ""
            
            # Get sender
            from_email = msg.get("From", "")
            # Extract email address from "Name <email@example.com>"
            if "<" in from_email:
                from_email = from_email.split("<")[1].split(">")[0]
            
            # Get body with proper encoding handling
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        payload = part.get_payload(decode=True)
                        if payload and isinstance(payload, bytes):
                            charset = part.get_content_charset() or 'utf-8'
                            try:
                                body = payload.decode(charset)
                            except (UnicodeDecodeError, LookupError):
                                try:
                                    body = payload.decode('utf-8', errors='replace')
                                except Exception:
                                    body = payload.decode('latin-1', errors='replace')
                        break
            else:
                payload = msg.get_payload(decode=True)
                if payload and isinstance(payload, bytes):
                    charset = msg.get_content_charset() or 'utf-8'
                    try:
                        body = payload.decode(charset)
                    except (UnicodeDecodeError, LookupError):
                        try:
                            body = payload.decode('utf-8', errors='replace')
                        except Exception:
                            body = payload.decode('latin-1', errors='replace')
            
            emails.append({
                "uid": uid.decode(),
                "from_email": from_email.strip(),
                "subject": str(subject),
                "body": body.strip()
            })
        
        return emails
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, *args):
        """Context manager exit"""
        self.disconnect()
