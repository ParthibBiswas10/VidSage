from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
import os 

def get_llm():
    return ChatGroq(
        model="openai/gpt-oss-120b",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2,
    )

def build_chain(Sys_prompt:str):
    llm=get_llm()
    build_prompt=ChatPromptTemplate.from_messages([
        ("system",Sys_prompt),
        ("human","{text}")
    ])

    return build_prompt|llm|StrOutputParser()

def extract_actions(trans:str)->str:
    chain=build_chain(
        "You are an expert meeting analyst. From the meeting transcript, "
        "extract all action items. For each provide:\n"
        "- Task description\n"
        "- Owner (who is responsible)\n"
        "- Deadline (if mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'"
    )
    return chain.invoke({"text": trans})

def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        "You are an expert meeting analyst. From the meeting transcript, "
        "extract all key decisions made. Format as a numbered list. "
        "If none found say 'No key decisions found.'"
    )
    return chain.invoke({"text": transcript})


def extract_questions(transcript: str) -> str:
    chain = build_chain(
        "From the meeting transcript, extract all unresolved questions "
        "or topics needing follow-up. Format as a numbered list. "
        "If none found say 'No open questions found.'"
    )
    return chain.invoke({"text": transcript})





"""
    Here's what happens:
1. build_chain("Extract all action items") calls the build_chain() function.
2. Inside that function, the chain (pipeline) is created using |.
3. return sends that assembled chain back.
4. The returned chain gets stored in the variable chain.
So basically:

build_chain() creates and returns the chain.

chain stores that returned chain.

Then later:
result = chain.invoke({"text": transcript})



Now chain is used to run the pipeline with your transcript.

Building the chain ≠ Running the chain.
- build_chain() → prepares and returns the pipeline.
- chain → holds that pipeline.
- chain.invoke() → actually runs it.

"""