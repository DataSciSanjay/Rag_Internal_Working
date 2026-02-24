from langgraph.graph import StateGraph
from app.ingestion.loader import load_document
from app.ingestion.preprocess import preprocess
from app.ingestion.enrichment import enrich_document
from app.ingestion.chunking import chunk_documents
from app.ingestion.embeddings import embed_texts
from app.ingestion.storage import insert_document, insert_version, insert_chunks, insert_embeddings
# from app.ingestion.jobs import create_job, complete_job
import uuid
from app.database import execute

def create_job(doc_id: str) -> str:
    job_id = str(uuid.uuid4())
    execute(
        "INSERT INTO ingestion_jobs (job_id, doc_id, status, chunk_count, embedding_count, error, created_at) "
        "VALUES (%s,%s,'running',0,0,NULL,NOW())",
        (job_id, doc_id)
    )
    return job_id

def complete_job(job_id: str, chunk_count: int, embedding_count: int):
    execute("""
        UPDATE ingestion_jobs
        SET status = 'completed',
            chunk_count = %s,
            embedding_count = %s
        WHERE job_id = %s
    """, (chunk_count, embedding_count, job_id))

def build_graph():

    builder = StateGraph(dict)

    def load_node(state):
        docs = load_document(state["path"])
        return {"docs": docs}

    def preprocess_node(state):
        docs = preprocess(state["docs"])
        return {"docs": docs}

    def metadata_node(state):
        meta = enrich_document(state["docs"])
        return {"docs": state["docs"], "meta": meta}

    def chunk_node(state):
        chunks = chunk_documents(state["docs"], state["meta"])
        return {"chunks": chunks}

    def embed_node(state):
        texts = [c["content"] for c in state["chunks"]]
        vectors = embed_texts(texts)
        return {"chunks": state["chunks"], "vectors": vectors}

    def store_node(state):
        insert_document(state["doc_id"], state["title"], "user_upload")
        insert_version(state["version_id"], state["doc_id"])
        insert_chunks(state["version_id"], state["chunks"])
        insert_embeddings(state["chunks"], state["vectors"])
        return {"status": "stored"}

    builder.add_node("load", load_node)
    builder.add_node("preprocess", preprocess_node)
    builder.add_node("metadata", metadata_node)
    builder.add_node("chunk", chunk_node)
    builder.add_node("embed", embed_node)
    builder.add_node("store", store_node)

    builder.set_entry_point("load")
    builder.add_edge("load", "preprocess")
    builder.add_edge("preprocess", "metadata")
    builder.add_edge("metadata", "chunk")
    builder.add_edge("chunk", "embed")
    builder.add_edge("embed", "store")

    return builder.compile()