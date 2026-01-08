from sklearn.feature_extraction.text import TfidfVectorizer
import ollama
import numpy as np

_vectorizer = TfidfVectorizer(
    stop_words="english",
    min_df=1
)

def embed_texts(texts):
    """Generate embeddings using Llama (Mistral) for French texts."""
    try:
        embeddings = []
        for text in texts:
            response = ollama.embeddings(
                model='mistral',
                prompt=f"Embed this French text: {text}"
            )
            embeddings.append(response['embedding'])
            print(f" Embedded text {len(embeddings)}/{len(texts)}")
        return np.array(embeddings)
    except Exception as e:
        print(f" Error using Llama, falling back to TF-IDF: {e}")
        # Fallback to TF-IDF
        return _vectorizer.fit_transform(texts)

def embed_query(query):
    """Embed a single French query using Llama."""
    try:
        response = ollama.embeddings(
            model='mistral',
            prompt=f"Embed this French query: {query}"
        )
        return np.array([response['embedding']])
    except Exception as e:
        print(f"❌ Error using Llama, falling back to TF-IDF: {e}")
        # Fallback to TF-IDF
        return _vectorizer.transform([query])

# Keep original TF-IDF functions as fallback
def embed_texts_tfidf(texts):
    return _vectorizer.fit_transform(texts)

def embed_query_tfidf(query):
    return _vectorizer.transform([query])
