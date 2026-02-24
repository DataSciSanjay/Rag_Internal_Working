from langchain_community.document_loaders import (
    PyPDFLoader,
    UnstructuredWordDocumentLoader,
    TextLoader,
    UnstructuredEmailLoader
)
import os


def load_document(path: str):
    """
    Load document based on file type.
    Returns list of LangChain Document objects.
    """

    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    if path.endswith(".pdf"):
        loader = PyPDFLoader(path)

    elif path.endswith(".docx"):
        loader = UnstructuredWordDocumentLoader(path)

    elif path.endswith(".eml"):
        loader = UnstructuredEmailLoader(path)

    elif path.endswith(".txt"):
        loader = TextLoader(path)

    else:
        raise ValueError("Unsupported file format")

    documents = loader.load()

    # Normalize page metadata
    for i, doc in enumerate(documents):
        doc.metadata["page"] = doc.metadata.get("page", i + 1)
        doc.metadata["source"] = path

    return documents