from dotenv import load_dotenv
from httpx import HTTPStatusError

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
    except HTTPStatusError as error:
        if error.response.status_code == 402:
            raise SystemExit(
                "Mistral rejected the request with HTTP 402 because this API "
                "account has no billing budget. Enable billing/add API credits "
                "in the Mistral account for MISTRAL_API_KEY, then run this again."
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
