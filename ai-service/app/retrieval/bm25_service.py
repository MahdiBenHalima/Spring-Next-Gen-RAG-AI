from rank_bm25 import BM25Okapi
from langchain_core.documents import Document



class BM25RetrieverService:
    def __init__(self, documents: list[Document]):
        self.documents = documents
        self.tokenized_documents = [
            self._tokenize(doc.page_content)
            for doc in documents
        ]
        self.bm25 = BM25Okapi(self.tokenized_documents)

    def _tokenize(self, text: str) -> list[str]:
        return text.lower().split()

    def search(self, query: str, k: int = 5) -> list[Document]:
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        return [
            self.documents[i]
            for i in ranked_indices[:k]
        ]