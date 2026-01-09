from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.database import base


class Emails(base):

    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    from_email = Column(String, index=True)
    subject = Column(String, index=True)
    body = Column(String, index=True)
    status = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"Email(id={self.id}, email={self.email}, from_email={self.from_email}, subject={self.subject}, body={self.body}, status={self.status}, created_at={self.created_at}, updated_at={self.updated_at})"