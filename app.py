"""VERSION 2: improved prompting + user controls. Run with:  streamlit run app.py"""
import json
from pathlib import Path

import streamlit as st

from config import MODEL, VERSION
from llm_utils import generate
from logger import log_event, save_story
from prompts import build_messages

WORLD = json.loads(Path("test_prompts.json").read_text(encoding="utf-8"))["world"]

st.set_page_config(page_title="Storytelling Assistant V2", page_icon="📖")
st.title("📖 AI Storytelling Assistant")
st.caption(f"Version 2: improved prompting and user controls. Model: {MODEL}")

for key, default in {"passages": [], "job": None, "has_draft": False,
                     "original": "", "secs": 0.0}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---- sidebar: setup and controls (each widget has a key so we can read it later)
with st.sidebar:
    st.header("Story setup")
    st.selectbox("Genre", ["Fantasy", "Mystery", "Science fiction", "Adventure", "Horror"], key="genre")
    st.text_area("Characters (include status, e.g. DEAD or alive)", WORLD["characters"], height=140, key="characters")
    st.text_input("Setting", WORLD["setting"], key="setting")
    st.text_area("World rules (one per line)", "\n".join(WORLD["facts"]), height=170, key="facts")
    st.header("Controls")
    st.selectbox("Tone", ["mysterious", "adventurous", "dark", "humorous", "hopeful"], key="tone")
    st.selectbox("Point of view", ["second person (you)", "first person (I)", "third person"], key="pov")
    st.slider("Words per passage", 100, 400, 200, 50, key="length")
    st.slider("Creativity (temperature)", 0.2, 1.2, 0.8, 0.1, key="temperature",
              help="Low = safer and more predictable. High = more surprising.")


def current_inputs():
    s = st.session_state
    return {"genre": s.genre, "characters": s.characters, "setting": s.setting,
            "facts": s.facts, "length": s.length, "tone": s.tone, "pov": s.pov}


# ---- button callbacks (they run before the page redraws)
def request(job):
    st.session_state.job = job


def new_story():
    st.session_state.passages = []
    st.session_state.has_draft = False


def undo_last():
    if st.session_state.passages:
        st.session_state.passages.pop()


def accept():
    text = st.session_state.draft_box
    st.session_state.passages.append(text)
    st.session_state.has_draft = False
    log_event(VERSION, {"event": "accepted", "edited_by_user": text != st.session_state.original,
                        "final_text": text})


def discard():
    st.session_state.has_draft = False
    log_event(VERSION, {"event": "discarded"})


# ---- main area
st.text_input("What happens? (your idea or action)", key="action",
              placeholder="Example: I ask Captain Mira Voss to guide us to Calder.")
c1, c2, c3 = st.columns(3)
c1.button("Generate next passage", on_click=request, args=("generate",))
c2.button("Start new story", on_click=new_story)
c3.button("Undo last part", on_click=undo_last)

# Run the AI (done here, BEFORE the draft box is drawn)
if st.session_state.job:
    st.session_state.job = None
    if not st.session_state.action.strip():
        st.warning("Please type an idea or action first.")
    else:
        messages = build_messages(current_inputs(), st.session_state.passages, st.session_state.action)
        try:
            with st.spinner("The AI is writing... this can take 10 to 60 seconds."):
                text, secs = generate(messages, st.session_state.temperature, st.session_state.length)
        except Exception as e:
            st.error(f"Could not reach the AI model. Is Ollama running? Details: {e}")
        else:
            st.session_state.draft_box = text
            st.session_state.original = text
            st.session_state.has_draft = True
            st.session_state.secs = secs
            log_event(VERSION, {"event": "generated", "turn": len(st.session_state.passages) + 1,
                                "action": st.session_state.action, "temperature": st.session_state.temperature,
                                "messages": messages, "output": text, "seconds": secs})

for i, p in enumerate(st.session_state.passages, 1):
    st.markdown(f"**Part {i}**")
    st.write(p)
    st.divider()

if st.session_state.has_draft:
    st.subheader("New draft: review and edit")
    st.text_area("Draft", key="draft_box", height=260, label_visibility="collapsed")
    st.caption(f"Generated in {st.session_state.secs} seconds. You can edit the text before accepting.")
    d1, d2, d3 = st.columns(3)
    d1.button("Accept and add", on_click=accept, type="primary")
    d2.button("Regenerate", on_click=request, args=("generate",))
    d3.button("Discard", on_click=discard)

if st.session_state.passages:
    st.download_button("Download story (.txt)", "\n\n".join(st.session_state.passages), file_name="story_v2.txt")
    if st.button("Save copy in outputs folder"):
        st.success(f"Saved: {save_story(VERSION, st.session_state.passages)}")
