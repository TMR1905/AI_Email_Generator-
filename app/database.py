from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base


# Load environment variables from .env file
load_dotenv()

# Define base first, before engine creation
# This ensures base is always available for imports, even if engine creation fails
base = declarative_base()

# Get DATABASE_URL from environment
# Format: postgresql+psycopg2://user:password@host:port/database
# The "+psycopg2" tells SQLAlchemy to use psycopg2-binary as the driver
DATABASE_URL = os.getenv("DATABASE_URL")

# If your DATABASE_URL doesn't have "+psycopg2", SQLAlchemy will still use it by default
# But you can explicitly specify it like: postgresql+psycopg2://...

engine = create_engine(
    DATABASE_URL,
    pool_size=10,  # Connection pool size
    max_overflow=20,  # Max connections beyond pool_size
    pool_pre_ping=True,  # Verify connections before using them
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def verify_connection():
    """Test function to verify psycopg2-binary is working"""
    try:
        # Try to create a connection
        connection = engine.connect()
        print("[OK] Successfully connected to PostgreSQL using psycopg2-binary!")
        print(f"   Driver: {engine.driver}")  # Should show 'psycopg2'
        connection.close()
        return True
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        return False
