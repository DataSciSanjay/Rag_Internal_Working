import uuid
from psycopg2.extras import Json
from app.database import execute

def insert_document(doc_id, title, source):
    execute(
        "INSERT INTO documents VALUES (%s,%s,%s,'US','internal',NOW())",
        (doc_id, title, source)
    )

def insert_version(version_id, doc_id):
    execute(
        "INSERT INTO doc_versions VALUES (%s,%s,1,NULL,NOW())",
        (version_id, doc_id)
    )

def insert_chunks(version_id, chunks):
    for c in chunks:
        execute("""
            INSERT INTO chunks
            (chunk_id,version_id,parent_id,content,metadata,is_boundary)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            c["chunk_id"],
            version_id,
            c["parent_id"],
            c["content"],
            Json(c["metadata"]),
            c["is_boundary"]
        ))

def insert_embeddings(chunks, vectors):
    for c, v in zip(chunks, vectors):
        execute("""
            INSERT INTO embeddings
            VALUES (%s,%s,%s,%s,NOW())
        """, (
            str(uuid.uuid4()),
            c["chunk_id"],
            v,
            "bge-large-en-v1.5"
        ))