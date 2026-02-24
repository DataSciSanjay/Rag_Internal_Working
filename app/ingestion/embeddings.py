import requests
from app.config import EMBEDDING_URL

def embed_texts(texts):
    r = requests.post(EMBEDDING_URL, json={"texts": texts}, timeout=120)
    return r.json()["embeddings"]