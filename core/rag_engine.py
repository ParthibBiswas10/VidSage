from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
import os
from core.vector_store import (
    build_VectorStore,
    load_vector_store,
    get_retriever,
)
def get_llm():
    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0.2,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )

def format_docs(docs):
    return "\n\n".join([doc.page_content for doc in docs])

def build_rag_chain(transcription:str):
    vector_store=build_VectorStore(transcription)
    retriver=get_retriever(vector_store,4)
    llm=get_llm()
    prompt=ChatPromptTemplate.from_messages(
        [("system",
             """You are an expert meeting assistant. Answer the user's question 
            based ONLY on the meeting transcript    context provided below.

        If the answer is not found in the context, say: 
        "I could not find this information in the meeting transcript."

        Always be concise and precise. If quoting someone, mention it clearly.

        Context from meeting transcript:
        {context}"""
        ),("human","{question}")]
    )

    chain=prompt|llm|StrOutputParser()
    return retriver,chain

def load_rag_chain():
    vector_store=load_vector_store()
    retriver=get_retriever(vector_store,4)
    llm=get_llm()
    prompt=ChatPromptTemplate.from_messages(
        [("system",
             """You are an expert meeting assistant. Answer the user's question 
            based ONLY on the meeting transcript    context provided below.

        If the answer is not found in the context, say: 
        "I could not find this information in the meeting transcript."

        Always be concise and precise. If quoting someone, mention it clearly.

        Context from meeting transcript:
        {context}"""
        ),("human","{question}")]
    )

    chain=prompt|llm|StrOutputParser()
    return retriver,chain
    
def ask_qn(query:str,retriver,chain):
    docs=retriver.invoke(query)
    context=format_docs(docs)
    answer=chain.invoke({
        "context":context,
        "question":query
    })
    
    return answer






