from dotenv import load_dotenv
from groq import APIStatusError

from core.extractor import (
    extract_actions,
    extract_key_decisions,
    extract_questions,
)
from core.summarize import gen_title, summarize
from core.transcriber import transcribe_all
from utils.audioprocessor import user_input


load_dotenv()


def main():
    source = input("Provide YouTube link or local audio/video path: ").strip()
    language = input("Transcription language (english/hinglish) [english]: ").strip().lower()
    language = language or "english"

    if language not in {"english", "hinglish"}:
        raise ValueError("Language must be 'english' or 'hinglish'.")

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
    print(gen_title(transcription))

    print("\n=== Summary ===")
    print(summarize(transcription))

    print("\n=== Action Items ===")
    print(extract_actions(transcription))

    print("\n=== Key Decisions ===")
    print(extract_key_decisions(transcription))

    print("\n=== Open Questions ===")
    print(extract_questions(transcription))


if __name__ == "__main__":
    main()
