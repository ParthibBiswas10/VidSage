from dotenv import load_dotenv
from groq import APIStatusError

from core.extractor import (
    extract_actions,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import build_rag_chain,ask_qn
from core.summarize import gen_title, summarize
from core.transcriber import transcribe_all
from utils.audioprocessor import user_input


load_dotenv()


def run_analysis(transcription: str) -> dict:
    print("\n=== Title ===")
    title = gen_title(transcription)
    print(title)

    print("\n=== Summary ===")
    summary = summarize(transcription)
    print(summary)

    print("\n=== Action Items ===")
    action_items = extract_actions(transcription)
    print(action_items)

    print("\n=== Key Decisions ===")
    decisions = extract_key_decisions(transcription)
    print(decisions)

    print("\n=== Open Questions ===")
    questions = extract_questions(transcription)
    print(questions)

    return {
        "title": title,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": decisions,
        "open_questions": questions,
    }


def run_pipeline(src: str, lang: str = "english") -> dict:
    chunks = user_input(src)
    transcription = transcribe_all(chunks, language=lang)

    print("\n=== Full Transcript ===")
    print(transcription)

    try:
        analysis = run_analysis(transcription)
        rag_chain = build_rag_chain(transcription)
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

    return {
        **analysis,
        "transcript": transcription,
        "rag_chain": rag_chain,
    }


if __name__ == "__main__":
    src = input("Enter yt url: ").strip()
    lang = input("english/hinglish: ").strip() or "english"
    result = run_pipeline(src, lang)

    print("\n" + "=" * 20)
    print(f"Title: {result['title']}")
    print(f"Summary: {result['summary']}")
    print(f"Action items: {result['action_items']}")
    print(f"Key decisions: {result['key_decisions']}")
    print(f"Open questions: {result['open_questions']}")

    print("\n=== RAG Chain ===")
    retriever, chain = result["rag_chain"]
    while True:
        query = input("\nAsk a question (or type 'exit' to quit): ").strip()
        if query.lower() == "exit":
            break
        answer = ask_qn(query, retriever, chain)
        print(f"Answer: {answer}")
