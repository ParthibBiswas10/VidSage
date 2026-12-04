from utils.audioprocessor import user_input
from dotenv import load_dotenv
from core.transcriber import transcribe_all
from core.extractor import extract_actions,extract_questions,extract_key_decisions
from core.summarize import summarize,gen_title
from core.rag_engine import build_rag_chain,ask_qn

load_dotenv()
def run_pipeline():

if __name__=="_main_":
    src=input("Enter yt url: ").strip()
    lang=input("english/hinglish: ").strip()
    result=run_pipeline(src,lang)

    print("\n"+"="*10)
    print(f"Title: {result['title']}")
    print(f"Summary: {result['summary']}")
    print(f"Action items: {result['action_items']}")
    print()