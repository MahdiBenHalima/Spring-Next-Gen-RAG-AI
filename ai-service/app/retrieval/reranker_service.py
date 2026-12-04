from functools import lru_cache
from sentence_transformers import CrossEncoder
from langchain_core.documents import Document


# Modèle CrossEncoder
@lru_cache(maxsize=1)
def get_model():
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_documents(
        vector_docs: list[Document],
        bm25_docs: list[Document],
        question: str,
        top_k: int = 5
) -> list[Document]:

    documents = []
    seen = set()

    # Fusion BM25 + PGVector sans doublons
    for doc in vector_docs + bm25_docs:

        key = (
            doc.metadata.get("document_id"),
            doc.metadata.get("chunk_index")
        )

        if key not in seen:
            seen.add(key)
            documents.append(doc)

    if not documents:
        return []

    # Création des paires (question, chunk)
    pairs = [
        (question, doc.page_content)
        for doc in documents
    ]

    # Calcul des scores CrossEncoder
    scores = get_model().predict(pairs)

    # Tri décroissant selon le score
    ranked = sorted(
        zip(scores, documents),
        key=lambda x: x[0],
        reverse=True
    )

    # Retourne les top_k meilleurs chunks
    return [
        doc
        for score, doc in ranked[:top_k]
    ]