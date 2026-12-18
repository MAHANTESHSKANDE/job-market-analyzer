import re
from functools import lru_cache
from threading import RLock
import numpy as np
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_LOCK = RLock()
@lru_cache(maxsize=1)
def get_embedding_model():
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu",
        trust_remote_code=False
    )
    return model
def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "")
    return text.strip()
def split_text(text, chunk_size=180, overlap=30):
    words = clean_text(text).split()
    if not words:
        return [""]
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        chunk = words[start:start + chunk_size]
        chunks.append(" ".join(chunk))
        if start + chunk_size >= len(words):
            break
    return chunks
def encode_long_text(model, text):
    chunks = split_text(text)
    embeddings = model.encode(
        chunks,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
        batch_size=16
    )
    embedding = np.mean(
        embeddings,
        axis=0
    )
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding
@lru_cache(maxsize=2048)
def get_job_embedding(document: str):
    with MODEL_LOCK:
        model = get_embedding_model()
        return encode_long_text(
            model,
            document
        )
def calculate_semantic_similarities(
    resume_text,
    job_documents
):
    if not job_documents:
        return []
    with MODEL_LOCK:
        model = get_embedding_model()
        resume_embedding = encode_long_text(
            model,
            resume_text
        )
        job_embeddings = np.vstack([
            get_job_embedding(document)
            for document in job_documents
        ])
        similarities = (
            job_embeddings @ resume_embedding
        )
        similarities = np.clip(
            similarities,
            0.0,
            1.0
        )
        return similarities.tolist()
def model_information():
    with MODEL_LOCK:
        model = get_embedding_model()
        return {
            "model_name": MODEL_NAME,
            "embedding_dimensions":
                model.get_sentence_embedding_dimension(),
            "device": str(model.device),
            "status": "ready"
        }
