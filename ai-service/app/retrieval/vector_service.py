from langchain_ollama import OllamaEmbeddings
from langchain_postgres import PGVector

from app.core.config import settings


COLLECTION_NAME = "tender_chunks"


def get_embeddings():
    return OllamaEmbeddings(
        model=settings.EMBEDDING_MODEL,
        base_url=settings.OLLAMA_BASE_URL
    )


def get_vector_store():
    return PGVector(
        embeddings=get_embeddings(),
        collection_name=COLLECTION_NAME,
        connection=settings.DATABASE_URL,
        use_jsonb=True
    )


def index_chunks(chunks) -> int:
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)
    return len(chunks)


def get_tender_retriever(tender_id: str, k: int = 15):
    vector_store = get_vector_store()

    return vector_store.as_retriever(
        search_kwargs={
            "k": k,
            "filter": {
                "tender_id": tender_id
            }
        }
    )