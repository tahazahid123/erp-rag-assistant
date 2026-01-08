from sklearn.metrics.pairwise import cosine_similarity
from rag.embeddings import embed_query
import numpy as np

def retrieve(question, chunks, embeddings, k=6):
    query_vec = embed_query(question)
    scores = cosine_similarity(query_vec, embeddings)[0]
    top_ids = np.argsort(scores)[-k:][::-1]
    return [chunks[i] for i in top_ids]
