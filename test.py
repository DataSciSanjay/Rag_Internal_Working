import psycopg2
from app.config import DATABASE_URL

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()
cur.execute("SELECT current_database(), inet_server_addr(), inet_server_port();")
print(cur.fetchall())

cur.close()
conn.close()