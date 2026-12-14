"""VidSage - Streamlit front end.

Place this file in the project root (next to the `core/` and `utils/` folders)
and run:  streamlit run app.py
"""
from __future__ import annotations

import math
import os
import re
import traceback

import streamlit as st
from dotenv import load_dotenv
from groq import APIStatusError

from core.extractor import (
    extract_actions,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import ask_qn, build_rag_chain
from core.summarize import gen_title, summarize
from core.transcriber import transcribe_all
from utils.audioprocessor import user_input

load_dotenv()

st.set_page_config(page_title="VidSage", page_icon="🎧", layout="wide")

LANGS = ["english", "hinglish"]
SUGGESTIONS = [
    "What are the main takeaways?",
    "What problem is this video trying to solve?",
    "Which tools or terms are mentioned?",
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');
.stApp, .stMarkdown, .stMarkdown p, .stMarkdown li, .stCaption, label, button p,
.stTabs [data-baseweb="tab"] p, [data-testid="stMetricValue"],
[data-testid="stMetricLabel"] p, [data-testid="stChatMessage"] p {
    font-family: 'Instrument Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.block-container { max-width: 1080px; padding-top: 2.5rem; }
h1 { letter-spacing: -0.02em; font-weight: 700; }
[data-testid="stForm"] { border: none; padding: 0; }
[data-testid="stSidebar"] .stButton button,
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button { width: 100%; }
[data-testid="stMetric"] {
    background: #fff; border: 1px solid #D9E1E8; border-radius: 10px; padding: .85rem 1rem;
}
.vs-hero h1 { font-size: 2.7rem; line-height: 1.08; max-width: 16ch; margin: 1rem 0 .9rem; }
.vs-hero p { font-size: 1.08rem; line-height: 1.6; color: #46535F; max-width: 58ch; }
.vs-wave { display: flex; align-items: center; gap: 4px; height: 76px; margin-top: 1.8rem; }
.vs-wave span { width: 6px; border-radius: 3px; background: #0B6E78; }
@media (max-width: 640px) {
    .vs-hero h1 { font-size: 2rem; }
    .vs-wave { gap: 3px; }
    .vs-wave span { width: 4px; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------- helpers
BULLET_RE = re.compile(r"^\s*(?:[-*•–]|\d+[.)])\s+")
EMPTY_RE = re.compile(r"^(none|no\b|n/a|nothing)", re.IGNORECASE)


def to_text(value) -> str:
    """Turn whatever the LLM helpers return (str / list / dict) into text."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return "; ".join(f"{k}: {to_text(v)}" for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return "\n".join(f"- {to_text(v)}" for v in value)
    return str(value).strip()


def to_items(value) -> list[str]:
    """Normalise a list-like result into clean one-line items."""
    if isinstance(value, (list, tuple)):
        items = [to_text(v) for v in value]
    else:
        items = [BULLET_RE.sub("", ln).strip() for ln in to_text(value).splitlines()]
    items = [i for i in items if i]
    if len(items) == 1 and EMPTY_RE.match(items[0]):
        return []
    return items


def friendly_api_error(err: APIStatusError) -> str:
    code = err.status_code
    if code == 401:
        return "Groq rejected the request: GROQ_API_KEY is missing or invalid. Check your .env file."
    if code in {402, 429}:
        return f"Groq rejected the request (HTTP {code}). Check billing, quota and rate limits, then try again."
    return f"Groq returned an error (HTTP {code}): {err}"


def waveform_html(n: int = 48) -> str:
    bars = []
    for i in range(n):
        envelope = math.sin(math.pi * (i + 0.5) / n)
        wobble = 0.55 + 0.45 * abs(math.sin(i * 0.9) * math.cos(i * 0.31))
        height = 10 + 62 * envelope * wobble
        bars.append(f'<span style="height:{height:.0f}px;opacity:{0.35 + 0.65 * envelope:.2f}"></span>')
    return f'<div class="vs-wave">{"".join(bars)}</div>'


def build_report(r: dict) -> str:
    def section(heading: str, items: list[str]) -> str:
        body = "\n".join(f"- {i}" for i in items) if items else "None found."
        return f"## {heading}\n\n{body}\n"

    return (
        f"# {r['title']}\n\nSource: {r['source']}\n\n"
        f"## Summary\n\n{to_text(r['summary'])}\n\n"
        + section("Action items", r["actions"]) + "\n"
        + section("Key decisions", r["decisions"]) + "\n"
        + section("Open questions", r["questions"])
    )


# ---------------------------------------------------------------- pipeline
def analyse(src: str, lang: str, status) -> dict:
    status.write("Downloading and splitting the audio…")
    chunks = user_input(src)

    status.write("Transcribing the audio…")
    transcript = transcribe_all(chunks, language=lang)

    status.write("Writing the title and summary…")
    title = gen_title(transcript)
    summary = summarize(transcript)

    status.write("Extracting action items, decisions and open questions…")
    actions = extract_actions(transcript)
    decisions = extract_key_decisions(transcript)
    questions = extract_questions(transcript)

    status.write("Indexing the transcript for Q&A…")
    rag_chain = build_rag_chain(transcript)

    st.session_state.run_id += 1
    return {
        "run_id": st.session_state.run_id,
        "source": src,
        "lang": lang,
        "title": to_text(title).strip('"'),
        "summary": summary,
        "actions": to_items(actions),
        "decisions": to_items(decisions),
        "questions": to_items(questions),
        "transcript": transcript,
        "rag_chain": rag_chain,
    }


def run_analysis(src: str, lang: str) -> dict | None:
    result, error, trace = None, None, None
    with st.status("Analysing video…", expanded=True) as status:
        try:
            result = analyse(src, lang, status)
        except APIStatusError as err:
            error = friendly_api_error(err)
        except Exception as err:  # noqa: BLE001 - show any failure in the UI
            error, trace = f"Something went wrong: {err}", traceback.format_exc()
        if error:
            status.update(label="Analysis failed", state="error", expanded=False)
        else:
            status.update(label="Analysis complete", state="complete", expanded=False)
    if error:
        st.error(error)
        if trace:
            with st.expander("Technical details"):
                st.code(trace)
    return result


# ------------------------------------------------------------------- state
def init_state() -> None:
    st.session_state.setdefault("result", None)
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("pending_q", None)
    st.session_state.setdefault("run_id", 0)


def reset_session() -> None:
    st.session_state.result = None
    st.session_state.messages = []
    st.session_state.pending_q = None


def set_pending(question: str) -> None:
    st.session_state.pending_q = question


# --------------------------------------------------------------------- UI
def render_empty_state() -> None:
    st.markdown(
        f"""<div class="vs-hero">
<h1>Paste a YouTube link. Get notes you can question.</h1>
<p>VidSage transcribes the audio, writes a summary, pulls out action items, decisions and open questions, then lets you ask follow-up questions about what was said.</p>
{waveform_html()}
</div>""",
        unsafe_allow_html=True,
    )
    st.caption("Start in the sidebar: paste a link, choose the spoken language, then select Analyse video.")


def render_list(items: list[str], empty: str) -> None:
    if items:
        st.markdown("\n".join(f"- {i}" for i in items))
    else:
        st.info(empty)


def answer_question(question: str, retriever, chain) -> None:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the transcript…"):
                answer = to_text(ask_qn(question, retriever, chain))
        except APIStatusError as err:
            st.error(friendly_api_error(err))
            return
        except Exception as err:  # noqa: BLE001
            st.error(f"Could not answer that: {err}")
            return
    st.session_state.messages += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]
    st.rerun()


def render_chat(r: dict) -> None:
    retriever, chain = r["rag_chain"]

    pending = st.session_state.pending_q
    if pending:
        st.session_state.pending_q = None
        answer_question(pending, retriever, chain)

    history = st.session_state.messages
    if not history:
        st.caption("Ask about anything said in the video. Answers are drawn from the transcript.")
        for col, q in zip(st.columns(len(SUGGESTIONS)), SUGGESTIONS):
            col.button(q, key=f"sug_{r['run_id']}_{q}", on_click=set_pending, args=(q,))

    for m in history:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    query = st.chat_input("Ask a question about this video")
    if query:
        answer_question(query, retriever, chain)

    if history:
        st.button("Clear conversation", on_click=lambda: st.session_state.update(messages=[]))


def render_results(r: dict) -> None:
    words = len(r["transcript"].split())

    st.title(r["title"])
    st.caption(f"Source: {r['source']} (spoken language: {r['lang'].title()})")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Transcript", f"{words:,} words", help=f"About {max(1, math.ceil(words / 200))} min to read")
    m2.metric("Action items", len(r["actions"]))
    m3.metric("Decisions", len(r["decisions"]))
    m4.metric("Open questions", len(r["questions"]))

    d1, d2, _ = st.columns([1, 1, 2])
    d1.download_button("Download report (.md)", build_report(r), file_name="vidsage_report.md", mime="text/markdown")
    d2.download_button("Download transcript (.txt)", r["transcript"], file_name="transcript.txt", mime="text/plain")

    tabs = st.tabs([
        "Summary",
        f"Action items ({len(r['actions'])})",
        f"Decisions ({len(r['decisions'])})",
        f"Open questions ({len(r['questions'])})",
        "Ask the video",
        "Transcript",
    ])

    with tabs[0]:
        st.markdown(to_text(r["summary"]))
    with tabs[1]:
        if r["actions"]:
            st.caption("Tick items off as you go.")
            for i, item in enumerate(r["actions"]):
                st.checkbox(item, key=f"action_{r['run_id']}_{i}")
        else:
            st.info("No action items were found in this video.")
    with tabs[2]:
        render_list(r["decisions"], "No key decisions were found in this video.")
    with tabs[3]:
        render_list(r["questions"], "No open questions were found in this video.")
    with tabs[4]:
        render_chat(r)
    with tabs[5]:
        st.text_area(
            "Full transcript", r["transcript"], height=460,
            key=f"transcript_{r['run_id']}", label_visibility="collapsed",
        )


def main() -> None:
    init_state()

    with st.sidebar:
        st.markdown("### VidSage")
        st.caption("Turn a video into notes you can question.")
        with st.form("analyse_form"):
            src = st.text_input("YouTube link", placeholder="https://www.youtube.com/watch?v=…")
            lang = st.radio("Spoken language", LANGS, format_func=str.title, horizontal=True)
            submitted = st.form_submit_button("Analyse video", type="primary")
        if st.session_state.result:
            st.button("Clear results", on_click=reset_session)
        if not os.getenv("GROQ_API_KEY"):
            st.warning("GROQ_API_KEY not found. Add it to your .env file and restart the app.")

    src = src.strip()
    current = st.session_state.result

    if submitted:
        if not src:
            st.warning("Paste a YouTube link in the sidebar first.")
        elif current and current["source"] == src and current["lang"] == lang:
            st.toast("This video is already analysed. Showing the existing results.")
        else:
            result = run_analysis(src, lang)
            if result:
                st.session_state.result = result
                st.session_state.messages = []
                st.session_state.pending_q = None

    if st.session_state.result:
        render_results(st.session_state.result)
    elif not submitted:
        render_empty_state()


main()