import pytest
from app.database import engine, SessionLocal, DATABASE_URL, verify_connection


class TestDatabaseConnection:
    """Test database connection and configuration"""
    
    def test_database_url_is_set(self):
        """Test that DATABASE_URL is configured"""
        assert DATABASE_URL is not None, "DATABASE_URL should be set in .env file"
        assert "postgresql" in DATABASE_URL.lower(), "DATABASE_URL should be a PostgreSQL connection string"
    
    def test_database_driver(self):
        """Test that psycopg2 driver is being used"""
        assert engine.driver == 'psycopg2', f"Expected psycopg2 driver, got {engine.driver}"
    
    def test_database_connection(self):
        """Test that we can connect to the database"""
        connection = engine.connect()
        assert connection is not None, "Should be able to create a connection"
        connection.close()
    
    def test_verify_connection_function(self):
        """Test the verify_connection helper function"""
        result = verify_connection()
        assert result is True, "verify_connection() should return True on success"
    
    def test_session_creation(self):
        """Test that we can create a database session"""
        db = SessionLocal()
        assert db is not None, "Should be able to create a session"
        db.close()
    
    def test_session_close(self):
        """Test that session closes properly"""
        db = SessionLocal()
        db.close()
        # If we get here without error, close worked
        assert True


class TestDatabaseConfiguration:
    """Test database engine configuration"""
    
    def test_engine_has_pool_size(self):
        """Test that engine has connection pool configured"""
        assert hasattr(engine.pool, '_size') or hasattr(engine.pool, 'size'), "Engine should have pool size configured"
    
    def test_pool_pre_ping_enabled(self):
        """Test that pool_pre_ping is enabled for connection verification"""
        assert engine.pool._pre_ping is True, "pool_pre_ping should be enabled"