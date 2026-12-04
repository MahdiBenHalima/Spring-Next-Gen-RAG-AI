from langchain_core.documents import Document

from app.retrieval.vector_service import (
    get_tender_retriever,
    get_vector_store
)

from app.retrieval.llm_extraction_service import (
    ask_llm_with_context
)

from app.retrieval.bm25_service import (
    BM25RetrieverService
)

from app.retrieval.reranker_service import (
    rerank_documents
)


def retrieve_vector_chunks(
        tender_id: str,
        question: str,
        k: int = 5
) -> list[Document]:

    retriever = get_tender_retriever(
        tender_id=tender_id,
        k=k
    )

    return retriever.invoke(question)


def retrieve_all_tender_chunks(
        tender_id: str
) -> list[Document]:

    vector_store = get_vector_store()

    return vector_store.similarity_search(
        query="appel d'offres exigences techniques fonctionnelles livrables délais technologies budget",
        k=50,
        filter={
            "tender_id": tender_id
        }
    )


def retrieve_bm25_chunks(
        tender_id: str,
        question: str,
        k: int = 5
) -> list[Document]:

    documents = retrieve_all_tender_chunks(
        tender_id
    )

    if not documents:
        return []

    bm25 = BM25RetrieverService(
        documents
    )

    return bm25.search(
        query=question,
        k=k
    )


def retrieve_relevant_chunks(
        tender_id: str,
        question: str,
        k: int = 10
) -> str:

    vector_docs = retrieve_vector_chunks(
        tender_id=tender_id,
        question=question,
        k=k
    )

    bm25_docs = retrieve_bm25_chunks(
        tender_id=tender_id,
        question=question,
        k=k
    )

    ranked_docs = rerank_documents(
        vector_docs=vector_docs,
        bm25_docs=bm25_docs,
        question=question,
        top_k=5
    )

    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted

    for i, doc in enumerate(ranked_docs):

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

    context = "\n\n".join(
        doc.page_content
        for doc in ranked_docs
    )

    return context


def answer_question_from_tender(
        tender_id: str,
        question: str
):

    context = retrieve_relevant_chunks(
        tender_id=tender_id,
        question=question,
        k=10
    )

    answer = ask_llm_with_context(
        question=question,
        context=context
    )

    return {

        "tender_id": tender_id,

        "question": question,

        "retrieval_strategy":
            "bm25_pgvector_crossencoder",

        "retrieved_context_length":
            len(context),

        "retrieved_context":
            context,

        "answer":
            answer

    }