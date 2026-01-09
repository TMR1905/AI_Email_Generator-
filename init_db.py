"""
Database initialization script
Run this once to create all tables in the database
"""
import os
from dotenv import load_dotenv

# Load .env first
load_dotenv()

# Verify DATABASE_URL exists before importing
if not os.getenv("DATABASE_URL"):
    raise ValueError("DATABASE_URL must be set in .env file")

# Import models first (they import base)
from app.models import Emails

# Import from database (base should be available now)
from app.database import engine, base

def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    base.metadata.create_all(bind=engine)
    print("[OK] Database tables created successfully!")
    print("Tables created: emails")

if __name__ == "__main__":
    init_db()