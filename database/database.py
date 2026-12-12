
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).parent / "app.db"


# =========================
# DATABASE CONNECTION
# =========================

def get_db_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    try:

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    except Exception:

        connection.close()

        raise


# =========================
# INITIALIZE DATABASE
# =========================

def initialize_database():

    connection = get_db_connection()

    try:

        schema_path = Path(__file__).parent / "schema.sql"

        with open(schema_path, "r", encoding="utf-8") as file:

            schema = file.read()

        connection.executescript(schema)

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# =========================
# DIRECT EXECUTION
# =========================

if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully.")
