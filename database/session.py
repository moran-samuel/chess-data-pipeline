from pathlib import Path
from sqlalchemy import text
from database.connection import engine

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def init_schema():
    """Apply schema.sql against the configured database. Safe to call
    repeatedly since the schema uses CREATE TABLE/INDEX IF NOT EXISTS."""
    schema_sql = SCHEMA_PATH.read_text()
    with engine.begin() as conn:
        conn.execute(text(schema_sql))
