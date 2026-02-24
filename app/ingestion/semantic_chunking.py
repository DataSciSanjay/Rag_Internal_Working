import numpy as np
from app.ingestion.embeddings import embed_texts

def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def semantic_split(text):
    sentences = text.split(". ")
    if len(sentences) < 2:
        return [text]

    vectors = embed_texts(sentences)

    chunks = []
    current = sentences[0]

    for i in range(1, len(sentences)):
        similarity = cosine(np.array(vectors[i-1]), np.array(vectors[i]))

        if similarity < 0.75:
            chunks.append(current)
            current = sentences[i]
        else:
            current += ". " + sentences[i]

    chunks.append(current)
    return chunks