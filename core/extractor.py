from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
import os 


def get_llm():
    return ChatMistralAI(model = "mistral-small-latest", mistral_api_key = os.getenv("MISTRAL_API_KEY"),temperature=0.2)

def build_chain(Sys_prompt:str):
    llm=get_llm()
    build_prompt=ChatPromptTemplate([
        ("system",Sys_prompt),
        ("human","{text}")
    ])

    return build_prompt|llm|StrOutputParser

