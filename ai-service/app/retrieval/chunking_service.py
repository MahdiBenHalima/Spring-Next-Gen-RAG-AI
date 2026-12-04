from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def create_chunks(text: str, tender_id: str, document_id: str) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    chunks = splitter.create_documents([text])

    for index, chunk in enumerate(chunks):
        chunk.metadata = {
            "tender_id": tender_id,
            "document_id": document_id,
            "chunk_index": index
        }

    return chunks