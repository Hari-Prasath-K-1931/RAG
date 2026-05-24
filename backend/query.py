import json
from typing import List

import numpy as np
from transformers import pipeline

import backend.db as db
from backend.ingest import create_embeddings

_generation_pipeline = None


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def retrieve_relevant_chunks(question: str, top_k: int = 4) -> List[str]:
    question_embedding = np.array(create_embeddings([question])[0], dtype=np.float32)
    rows = db.fetch_all_embeddings()
    scored = []
    for row in rows:
        vector = np.array(json.loads(row["vector"]), dtype=np.float32)
        score = _cosine_similarity(question_embedding, vector)
        scored.append((score, row["chunk_text"]))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]


def build_prompt(question: str, contexts: List[str]) -> str:
    context_text = "\n\n---\n\n".join(contexts)
    prompt = (
        "You are a local retrieval-augmented generation assistant. "
        "Use the provided document excerpts to answer the user question accurately and concisely. "
        "If the answer is not contained in the context, say you do not know rather than inventing details.\n\n"
        "Context:\n" + context_text + "\n\n"
        "Question: " + question + "\n"
        "Answer:"
    )
    return prompt


def get_generation_pipeline():
    global _generation_pipeline
    if _generation_pipeline is None:
        _generation_pipeline = pipeline(
            "text-generation",
            model="distilgpt2",
            device=-1,
            return_full_text=False,
            max_length=512,
        )
    return _generation_pipeline


def generate_answer(question: str, contexts: List[str]) -> str:
    prompt = build_prompt(question, contexts)
    generator = get_generation_pipeline()
    outputs = generator(prompt, max_new_tokens=256, do_sample=False, temperature=0.0)
    generated = outputs[0]["generated_text"].strip()
    if generated.startswith(prompt):
        generated = generated[len(prompt) :].strip()
    return generated
