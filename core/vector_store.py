import os
from langchian_text_splitters import RecursiveCharacterSplitter
from langchain_core.documents import documents
from langchain_chroma import Chroma
from langchian_community.embeddings import HuggingFaceEmbeddings

dir="chroma_db"
collection_name="stored_transcript"
EmbeddingModel="all-MiniLM-L6-v2"

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=EmbeddingModel

    )

def buuild_VectorStore(transcript:str)->Chroma:
    print(building vectore store...)

