# from langgraph.graph import StateGraph
# from app.ingestion.loader import load_document
# from app.ingestion.preprocess import preprocess
# from app.ingestion.enrichment import enrich_document
# from app.ingestion.chunking import chunk_documents
# from app.ingestion.embeddings import embed_texts
# from app.ingestion.storage import insert_document, insert_version, insert_chunks, insert_embeddings
# from app.ingestion.jobs import create_job, complete_job

# def build_graph():

#     builder = StateGraph(dict)

#     def load_node(state):
#         docs = load_document(state["path"])
#         return {"docs": docs}

#     def preprocess_node(state):
#         docs = preprocess(state["docs"])
#         return {"docs": docs}

#     def metadata_node(state):
#         meta = enrich_document(state["docs"])
#         return {"docs": state["docs"], "meta": meta}

#     def chunk_node(state):
#         chunks = chunk_documents(state["docs"], state["meta"])
#         return {"chunks": chunks}

#     def embed_node(state):
#         texts = [c["content"] for c in state["chunks"]]
#         vectors = embed_texts(texts)
#         return {"chunks": state["chunks"], "vectors": vectors}

#     def store_node(state):
#         insert_document(state["doc_id"], state["title"], "user_upload")
#         insert_version(state["version_id"], state["doc_id"])
#         insert_chunks(state["version_id"], state["chunks"])
#         insert_embeddings(state["chunks"], state["vectors"])
#         return {"status": "stored"}

#     builder.add_node("load", load_node)
#     builder.add_node("preprocess", preprocess_node)
#     builder.add_node("metadata", metadata_node)
#     builder.add_node("chunk", chunk_node)
#     builder.add_node("embed", embed_node)
#     builder.add_node("store", store_node)

#     builder.set_entry_point("load")
#     builder.add_edge("load", "preprocess")
#     builder.add_edge("preprocess", "metadata")
#     builder.add_edge("metadata", "chunk")
#     builder.add_edge("chunk", "embed")
#     builder.add_edge("embed", "store")

#     return builder.compile()

# from langgraph.graph import StateGraph
# from app.ingestion.loader import load_document
# from app.ingestion.preprocess import preprocess
# from app.ingestion.enrichment import enrich_document
# from app.ingestion.chunking import chunk_documents
# from app.ingestion.embeddings import embed_texts
# from app.ingestion.storage import insert_document, insert_version, insert_chunks, insert_embeddings
# from app.ingestion.jobs import create_job, complete_job

# def build_graph():
#     builder = StateGraph(dict)

#     def load_node(state):
#         docs = load_document(state["path"])
#         return {
#             "docs": docs,
#             "doc_id": state["doc_id"],
#             "version_id": state["version_id"],
#             "title": state["title"]
#         }

#     def preprocess_node(state):
#         docs = preprocess(state["docs"])
#         return {
#             "docs": docs,
#             "doc_id": state["doc_id"],
#             "version_id": state["version_id"],
#             "title": state["title"]
#         }

#     def metadata_node(state):
#         meta = enrich_document(state["docs"])
#         return {
#             "docs": state["docs"],
#             "meta": meta,
#             "doc_id": state["doc_id"],
#             "version_id": state["version_id"],
#             "title": state["title"]
#         }

#     def chunk_node(state):
#         chunks = chunk_documents(state["docs"], state["meta"])
#         return {
#             "chunks": chunks,
#             "doc_id": state["doc_id"],
#             "version_id": state["version_id"],
#             "title": state["title"]
#         }

#     def embed_node(state):
#         texts = [c["content"] for c in state["chunks"]]
#         vectors = embed_texts(texts)
#         return {
#             "chunks": state["chunks"],
#             "vectors": vectors,
#             "doc_id": state["doc_id"],
#             "version_id": state["version_id"],
#             "title": state["title"]
#         }

#     def store_node(state):
#         insert_document(state["doc_id"], state["title"], "user_upload")
#         insert_version(state["version_id"], state["doc_id"])
#         insert_chunks(state["version_id"], state["chunks"])
#         insert_embeddings(state["chunks"], state["vectors"])
#         return {
#             "status": "stored",
#             "doc_id": state["doc_id"]
#         }

#     builder.add_node("load", load_node)
#     builder.add_node("preprocess", preprocess_node)
#     builder.add_node("metadata", metadata_node)
#     builder.add_node("chunk", chunk_node)
#     builder.add_node("embed", embed_node)
#     builder.add_node("store", store_node)

#     builder.set_entry_point("load")
#     builder.add_edge("load", "preprocess")
#     builder.add_edge("preprocess", "metadata")
#     builder.add_edge("metadata", "chunk")
#     builder.add_edge("chunk", "embed")
#     builder.add_edge("embed", "store")

#     return builder.compile()

from langgraph.graph import StateGraph
from app.ingestion.loader import load_document
from app.ingestion.preprocess import preprocess
from app.ingestion.enrichment import enrich_document
from app.ingestion.chunking import chunk_documents
from app.ingestion.embeddings import embed_texts
from app.ingestion.storage import (
    insert_document,
    insert_version,
    insert_chunks,
    insert_embeddings
)
from app.database import execute
import uuid

### JOB TRACKING HELPERS

def create_job(doc_id: str) -> str:
    job_id = str(uuid.uuid4())
    execute("""
        INSERT INTO ingestion_jobs (job_id, doc_id, status, chunk_count, embedding_count, error, created_at)
        VALUES (%s,%s,'running',0,0,NULL,NOW())
    """, (job_id, doc_id))
    return job_id

def complete_job(job_id: str, chunk_count: int, embedding_count: int):
    execute("""
        UPDATE ingestion_jobs
        SET status = 'completed',
            chunk_count = %s,
            embedding_count = %s
        WHERE job_id = %s
    """, (chunk_count, embedding_count, job_id))

def fail_job(job_id: str, error_msg: str):
    execute("""
        UPDATE ingestion_jobs
        SET status = 'failed',
            error = %s
        WHERE job_id = %s
    """, (error_msg, job_id))


### INDEX REGISTRATION HELPERS

def register_index(index_id: str, name: str, idx_type: str, embedding_model: str):
    execute("""
        INSERT INTO index_catalog (index_id, name, type, embedding_model, created_at)
        VALUES (%s,%s,%s,%s,NOW())
    """, (index_id, name, idx_type, embedding_model))


def register_index_source(index_id: str, version_id: str):
    execute("""
        INSERT INTO index_sources (index_id, version_id)
        VALUES (%s,%s)
    """, (index_id, version_id))


### PARENT SUMMARY HELPER (OPTIONAL)

def insert_parent_summary(parent_id: str, version_id: str, summary_text: str):
    execute("""
        INSERT INTO parent_index (parent_id, version_id, summary, created_at)
        VALUES (%s,%s,%s,NOW())
    """, (parent_id, version_id, summary_text))


def build_graph():

    builder = StateGraph(dict)

    def load_node(state):
        docs = load_document(state["path"])
        # create job tracking
        job_id = create_job(state["doc_id"])
        return {
            "docs": docs,
            "doc_id": state["doc_id"],
            "version_id": state["version_id"],
            "title": state["title"],
            "job_id": job_id
        }

    def preprocess_node(state):
        docs = preprocess(state["docs"])
        return {
            **state,
            "docs": docs
        }

    def metadata_node(state):
        meta = enrich_document(state["docs"])
        return {
            **state,
            "meta": meta
        }

    def chunk_node(state):
        chunks = chunk_documents(state["docs"], state["meta"])
        return {
            **state,
            "chunks": chunks
        }

    def embed_node(state):
        texts = [c["content"] for c in state["chunks"]]
        vectors = embed_texts(texts)
        return {
            **state,
            "vectors": vectors
        }

    def store_node(state):

        # 1) Insert document + version
        insert_document(state["doc_id"], state["title"], "user_upload")
        insert_version(state["version_id"], state["doc_id"])

        # 2) Insert chunks + embeddings
        insert_chunks(state["version_id"], state["chunks"])
        insert_embeddings(state["chunks"], state["vectors"])

        # 3) Index registration
        index_id = str(uuid.uuid4())
        register_index(index_id, "default_vector", "vector", "bge-large-en-v1.5")
        register_index_source(index_id, state["version_id"])

        # 4) Parent summary creation (if summary flag)
        # If ENABLE_SUMMARY = true in config, and summarizer available
        from app.config import ENABLE_SUMMARY
        if ENABLE_SUMMARY:
            from app.ingestion.summarizer import summarize_document
            for chunk in state["chunks"]:
                if chunk["parent_id"] and chunk["metadata"]["level"] == "parent":
                    summary = summarize_document(chunk["content"])
                    insert_parent_summary(chunk["parent_id"], state["version_id"], summary)

        # 5) Complete job
        chunk_count = len(state["chunks"])
        embedding_count = len(state["vectors"])
        complete_job(state["job_id"], chunk_count, embedding_count)

        return {"status": "stored", "doc_id": state["doc_id"]}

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
