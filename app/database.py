import psycopg2
from psycopg2.extras import RealDictCursor

from app.config import DATABASE_URL

def get_connection():
    return psycopg2.connect(DATABASE_URL)

def execute(query, params=None):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(query, params)
    conn.commit()
    cur.close()
    conn.close()