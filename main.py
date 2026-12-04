from utils.audioprocessor import user_input
from dotenv import load_dotenv
from core.transcriber import transcribe_all
from core.extractor import extract_actions,extract_questions,extract_key_decisions
from core.summarize import summarize,gen_title
from core.rag_engine import build_rag_chain,ask_qn

load_dotenv()
def run_pipeline(src:string,lang:str="english")->dict:
    print("here wo goooo..")
    chunks = user_input(source)
    transcription = transcribe_all(chunks, language=language)

    print("\n=== Full Transcript ===")
    print(transcription)

    try:
        run_analysis(transcription)
    except APIStatusError as error:
        status_code = error.status_code
        if status_code == 401:
            raise SystemExit(
                "Groq rejected the request because GROQ_API_KEY is missing or invalid."
            ) from None
        if status_code in {402, 429}:
            raise SystemExit(
                f"Groq rejected the request with HTTP {status_code}. "
                "Check the account billing/quota and rate limits, then try again."
            ) from None
        raise

    def run_analysis(transcription):
    print("\n=== Title ===")
    title=gen_title(transcription)

    print("\n=== Summary ===")
    print(summarize(transcription))

    print("\n=== Action Items ===")
    print(extract_actions(transcription))

    print("\n=== Key Decisions ===")
    print(extract_key_decisions(transcription))

    print("\n=== Open Questions ===")
    print(extract_questions(transcription))
    rag_chain=build_rag_chain(transcription)

    return{
        title": title,
        "transcript": transcription,
        "summary": summary,
        "action_items": action_item,
        "key_decisions": decisions,
        "open_questions": questions,
        "rag_chain": rag_chain,
    }



if __name__=="_main_":
    src=input("Enter yt url: ").strip()
    lang=input("english/hinglish: ").strip()
    result=run_pipeline(src,lang)

    print("\n"+"="*10)
    print(f"Title: {result['title']}")
    print(f"Summary: {result['summary']}")
    print(f"Action items: {result['action_items']}")
    print()