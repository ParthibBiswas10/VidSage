from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

dir = "chroma_db"
collection_name = "stored_transcript"
EmbeddingModel = "all-MiniLM-L6-v2"

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=EmbeddingModel
    )

def build_VectorStore(transcript: str) -> Chroma:
    if not transcript or not transcript.strip():
        raise ValueError("Transcript must not be empty")

    print("Building vector store...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )
    chunks = splitter.split_text(transcript)

    docs = [
        Document(
            page_content=chunk,
            metadata={"chunk_index": i},
        )
        for i, chunk in enumerate(chunks)
    ]

    return Chroma.from_documents(
        documents=docs,
        embedding=get_embeddings(),
        collection_name=collection_name,
        persist_directory=dir,
    )

def load_VectorStore() -> Chroma:
    return Chroma(
        collection_name=collection_name,
        persist_directory=dir,
        embedding=get_embeddings(),
    )

def load_vector_store() -> Chroma:
    return load_VectorStore()

def get_retriver(data: Chroma, k: int = 4):
    return data.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k},
    )

def get_retriever(data: Chroma, k: int = 4):
    return get_retriver(data, k)



