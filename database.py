import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

def get_db_connection():
    """Establishes a connection to the SQLite database with Row Factory configured."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign keys support
    return conn

def query_db(query, args=(), one=False):
    """Executes a query and returns the results as list of dicts (or a single dict if one=True)."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        rv = cur.fetchall()
        cur.close()
        conn.close()
        
        # Convert row objects to standard dicts
        results = [dict(row) for row in rv]
        if one:
            return results[0] if results else None
        return results
    except Exception as e:
        cur.close()
        conn.close()
        raise e

def execute_db(query, args=()):
    """Executes a SQL query that modifies the database (INSERT, UPDATE, DELETE).
    Returns the lastrowid or rowcount depending on operation.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, args)
        conn.commit()
        last_id = cur.lastrowid
        cur.close()
        conn.close()
        return last_id
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        raise e
