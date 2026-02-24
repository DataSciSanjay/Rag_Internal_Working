import uuid
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.ingestion.semantic_chunking import semantic_split

def chunk_documents(docs, document_metadata):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = []

    for doc in docs:
        parent_id = str(uuid.uuid4())
        page = doc.metadata.get("page", 0)

        # Parent (page-level)
        chunks.append({
            "chunk_id": parent_id,
            "parent_id": None,
            "content": doc.page_content,
            "metadata": {**document_metadata, "level": "parent", "page": page},
            "is_boundary": False
        })

        semantic_parts = semantic_split(doc.page_content)

        child_chunks = []
        for part in semantic_parts:
            child_chunks.extend(splitter.split_text(part))

        for i, child in enumerate(child_chunks):
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "parent_id": parent_id,
                "content": child,
                "metadata": {**document_metadata, "level": "child", "page": page},
                "is_boundary": i < 2 or i >= len(child_chunks) - 2
            })

    return chunks