import os
from langchian_text_splitters import RecursiveCharacterSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchian_community.embeddings import HuggingFaceEmbeddings

dir="chroma_db"
collection_name="stored_transcript"
EmbeddingModel="all-MiniLM-L6-v2"

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=EmbeddingModel

    )

def build_VectorStore(transcript:str)->Chroma:
    print("building vectore store...")
    splitter=RecursiveCharacterSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunk=splitter.split_text(transcript)
    print("==============splitted transcript for vector store===============")
    print(chunk)

    print("==========================")

    docs=[]
    for i,chunk in enumerate(chunks):
        doc=Document(
         page_content=chunk,
            metadata={'chunk_index': i}
        )
        docs.append(doc)

    embedding=get_embeddings()

    vector_store=Chroma.from_documents(
        documents=docs,
        embeddings=embedding,
        collection_name=collection_name,
        persist_directory=dir
    )
    return vector_store

def load_VectorStore()->Chroma:
    embeddings=get_embeddings()
    vector_store=Chroma(
        collection_name=collection_name,
        persist_directory=dir,
        embeddings=embeddings
    )
    return vectore_store


def get_retriver(data:Chroma,k:int=4):
    return data.as_retriever(
        search_type='similarity',
        search_kwargs={"k":k}
    )



