import os
import time

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

MODEL = "qwen/qwen3.8-27b"
OTPM_LIMIT = 1000         # output tokens per minute allowed on your Groq account
CHUNK_CHARS = 2500        # transcript characters per chunk
CHUNK_TOKENS = 400        # max output tokens for each chunk's notes
CONDENSE_TOKENS = 300     # max output tokens when condensing notes
SUMMARY_TOKENS = 400      # final summary
DECISIONS_TOKENS = 300    # final key decisions
ACTIONS_TOKENS = 600      # final action items (needs the most room)
TITLE_TOKENS = 40         # meeting title
NOTES_LIMIT_CHARS = 9000  # condense notes if they grow beyond this

_calls = []  # (timestamp, requested_tokens) for calls in the last 60 seconds


def get_llm(max_tokens: int):
    return ChatGroq(
        model=MODEL,
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2,
        max_tokens=max_tokens,
        reasoning_effort="none",  # no tokens spent on hidden reasoning
        max_retries=6,
    )


def _throttle(tokens):
    """Wait until this call fits inside the per-minute output-token budget."""
    while True:
        now = time.time()
        _calls[:] = [(t, n) for t, n in _calls if now - t < 60]
        if sum(n for _, n in _calls) + tokens <= OTPM_LIMIT:
            _calls.append((now, tokens))
            return
        time.sleep(max(_calls[0][0] + 60 - now, 0) + 0.5)


def _ask(template, text, max_tokens):
    """One model call. Returns (answer, was_cut_off)."""
    _throttle(max_tokens)
    llm = get_llm(max_tokens)
    response = (ChatPromptTemplate.from_template(template) | llm).invoke({"text": text})
    cut_off = response.response_metadata.get("finish_reason") == "length"
    return response.content.strip(), cut_off


NO_CHATTER = "Output only the requested content. Do not add notes, comments or corrections."

CHUNK_PROMPT = (
    "You are taking notes on one part of a meeting transcript. Write short bullet "
    "points in English (at most 10 bullets) covering the main points, decisions and tasks.\n"
    "For every task write: Owner - task - deadline. Use the names exactly as spoken. "
    "If the owner is unclear, write 'Owner unclear'. Never guess an owner.\n"
    + NO_CHATTER + "\n\nTranscript part:\n{text}"
)

CONDENSE_PROMPT = (
    "Merge these meeting notes into one shorter set of bullet points. Keep every "
    "decision and every task with its owner and deadline exactly as written. "
    "Remove repeats.\n" + NO_CHATTER + "\n\nNotes:\n{text}"
)

SUMMARY_PROMPT = (
    "From these meeting notes, write a clear summary in one or two short paragraphs, "
    "in English. Be precise about who does what and when.\n" + NO_CHATTER + "\n\nNotes:\n{text}"
)

DECISIONS_PROMPT = (
    "From these meeting notes, list the decisions the group made as short bullet "
    "points, with a few words of reason for each. Write 'None mentioned' if there "
    "are none.\n" + NO_CHATTER + "\n\nNotes:\n{text}"
)

ACTIONS_PROMPT = (
    "From these meeting notes, list ALL action items grouped by person. Include "
    "every person who has a task. Use one short line per task with its deadline "
    "if mentioned. The same task may appear several times in the notes (for example "
    "in the discussion and again in a recap): list each task only once, with its "
    "most specific deadline. Use only the owners stated in the notes. If two notes disagree "
    "about who owns a task, choose the person who said they would do it. Write "
    "'None mentioned' if there are none.\n" + NO_CHATTER + "\n\nNotes:\n{text}"
)


def split_transcript(transcript: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_CHARS,
        chunk_overlap=200
    )
    return splitter.split_text(transcript)


def summarize(transcript: str, progress=print) -> str:
    chunks = split_transcript(transcript)
    if not chunks:
        return "The transcript is empty."

    notes = []
    for i, chunk in enumerate(chunks, 1):
        progress(f"Summarising part {i}/{len(chunks)}...")
        note, cut_off = _ask(CHUNK_PROMPT, chunk, CHUNK_TOKENS)
        if cut_off:
            progress(f"  Notes for part {i} were cut off. Lower CHUNK_CHARS to fix this.")
        notes.append(note)

    while len(notes) > 1 and sum(len(n) for n in notes) > NOTES_LIMIT_CHARS:
        progress("Condensing notes...")
        notes = [
            _ask(CONDENSE_PROMPT, "\n\n".join(notes[i:i + 4]), CONDENSE_TOKENS)[0]
            for i in range(0, len(notes), 4)
        ]

    all_notes = "\n\n".join(notes)
    sections = []
    for title, prompt, tokens in (
        ("Summary", SUMMARY_PROMPT, SUMMARY_TOKENS),
        ("Key Decisions", DECISIONS_PROMPT, DECISIONS_TOKENS),
        ("Action Items", ACTIONS_PROMPT, ACTIONS_TOKENS),
    ):
        progress(f"Writing {title.lower()}...")
        text, cut_off = _ask(prompt, all_notes, tokens)
        if cut_off:
            text += "\n\n[Warning: this section was cut off. Raise its token limit.]"
        sections.append(f"## {title}\n{text}")

    return "\n\n".join(sections)


def generate_title(transcript: str) -> str:
    llm = get_llm(TITLE_TOKENS)

    title_chain = (
        RunnablePassthrough() | RunnableLambda(lambda x: {"text": x}) |
        ChatPromptTemplate.from_messages([
            (
                "system",
                "Based on the meeting transcipt, generate a short professional meeting title "
                "(max 8 words). Only return the title, nothing else."
            ),
            ("human", "{text}"),
        ])
        | llm
        | StrOutputParser()
    )

    _throttle(TITLE_TOKENS)
    return title_chain.invoke(transcript[:2000])