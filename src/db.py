from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src import config


def get_engine():
    """Return a SQLAlchemy engine connected to SQL Server (Windows Authentication)."""
    url = URL.create(
        "mssql+pyodbc",
        host=config.SQL_SERVER,
        database=config.SQL_DATABASE,
        query={
            "driver": config.SQL_DRIVER,
            "trusted_connection": "yes",
            "TrustServerCertificate": "yes",
        },
    )
    return create_engine(url, fast_executemany=True)

def test_connection():
    """Print the connected database name and number of staging tables."""
    engine = get_engine()
    with engine.connect() as conn:
        db_name = conn.execute(text("SELECT DB_NAME()")).scalar()
        db_name = conn.execute(text("SELECT DB_NAME()")).scalar()
        tables = conn.execute(
            text("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = 'stg'")
        ).scalar()
    print(f"Connected to database: {db_name}")
    print(f"Staging tables found: {tables}")
    
if __name__ == "__main__":
    test_connection()