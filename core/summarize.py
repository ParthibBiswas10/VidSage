from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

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

    chunks=split_transcript(transcript)

    chunk_summaries=[sum_chain.invoke({"text":chunk})for chunk in chunks]
    combined = "\n\n".join(chunk_summaries)

    combined_prompt=ChatPromptTemplates.from_messages(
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
    title_prompt=ChatPromptTemplate([
        ("system",
        "Based on the transcript generate a short Professional title"
        "max 8 words,only return title, nothiung else"
        ),
        ("human","{text}")
    ])

    title_chain=title_prompt|llm|StrOutputParser

    return title_chain.invoke(transcript[:2000])