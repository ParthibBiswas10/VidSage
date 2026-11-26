from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os


def get_llm():
    return ChatMistralAI(
        model="mistral-small-latest",
        mistral_api_key=os.getenv("MISTRAL_API_KEY"),
        temperature=0.2,
    )


def splitTrans(trans:str)->list:
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200
    )
    return splitter.split_text(trans)

def summarize(transcript:str)->str:
    llm=get_llm()
    map_prompt=ChatPromptTemplate.from_messages(
        [
            ("system","Summarize this portion of a meeting concisely"),
            ("human","{text}"),
        ]
    )

    sum_chain=map_prompt | llm |StrOutputParser()

    chunks=splitTrans(transcript)

    chunk_summaries=[sum_chain.invoke({"text":chunk})for chunk in chunks]
    combined = "\n\n".join(chunk_summaries)

    combined_prompt=ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an expert meeting summarizer. Combine these partial summaries "
                "into one final professional meeting summary in bullet points.",
            ),
            ("human","{text}")
        ]
    )

    combined_chain = combined_prompt | llm | StrOutputParser()

    return combined_chain.invoke({"text": combined})

def gen_title(trans:str)->str:
    llm=get_llm()
    title_prompt=ChatPromptTemplate.from_messages([
        (
            "system",
            "Based on the transcript generate a short professional title. "
            "Use a maximum of 8 words and return only the title.",
        ),
        ("human", "{text}")
    ])

    title_chain=title_prompt|llm|StrOutputParser()

    return title_chain.invoke({"text": trans[:2000]}).strip()