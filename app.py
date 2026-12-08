import html
import json
import time
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

st.set_page_config(page_title="StudyMate", page_icon="🎓", layout="centered")

CSS = """
#MainMenu, footer {visibility: hidden;}
[data-testid="stToolbar"] {display: none;}
header {background: transparent !important;}

.stApp {
  background:
    radial-gradient(900px 500px at 12% -5%, rgba(139,92,246,0.22), transparent 60%),
    radial-gradient(800px 500px at 95% 8%, rgba(34,211,238,0.14), transparent 60%),
    #0b0f1a;
  background-attachment: fixed;
  color: #e5e7eb;
}
.block-container {padding-top: 2rem; max-width: 820px; margin: 0 auto;}

.stApp p, .stApp label, .stApp li, .stApp small,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 {color: #e5e7eb;}
.stApp [data-testid="stCaptionContainer"] {color: #8b93a7;}
hr {border-color: rgba(255,255,255,0.08);}

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #111729 0%, #0a0e19 100%);
  border-right: 1px solid rgba(255,255,255,0.07);
}

.stApp .hero {
  padding: 1.6rem 1.8rem; margin-bottom: 1.5rem; border-radius: 20px;
  background: linear-gradient(135deg, rgba(139,92,246,0.16), rgba(34,211,238,0.07));
  border: 1px solid rgba(139,92,246,0.35);
  box-shadow: 0 10px 40px rgba(139,92,246,0.15);
}
.stApp .hero h1 {
  margin: 0; font-size: 2.2rem; font-weight: 800; letter-spacing: -0.5px;
  background: linear-gradient(90deg, #c4b5fd, #67e8f9);
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; color: transparent;
}
.stApp .hero p {margin: 0.3rem 0 1rem 0; color: #9aa3b8;}
.stApp .hero .pill {
  display: inline-block; padding: 3px 13px; margin-right: 8px; border-radius: 999px;
  font-size: 0.78rem; font-weight: 600; color: #c4b5fd;
  background: rgba(139,92,246,0.14); border: 1px solid rgba(139,92,246,0.4);
}

[data-testid="stChatMessage"] {
  background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px; padding: 1rem 1.2rem; margin-bottom: 0.8rem;
}
[data-testid="stChatInput"] {
  background: #111827; border: 1px solid rgba(139,92,246,0.35); border-radius: 16px;
}
[data-testid="stChatInput"] textarea {color: #e5e7eb !important;}
[data-testid="stBottom"] > div {background: #0b0f1a;}

pre {background: #0d1220 !important; border: 1px solid rgba(255,255,255,0.08);
  border-radius: 12px;}

.stButton > button, .stDownloadButton > button {
  width: 100%; border-radius: 12px; padding: 0.65rem 1rem; color: #e5e7eb;
  background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.14);
  transition: all 0.18s ease;
}
.stButton > button p, .stDownloadButton > button p {color: #e5e7eb;}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: #8b5cf6; background: rgba(139,92,246,0.14);
  transform: translateY(-2px); box-shadow: 0 8px 22px rgba(139,92,246,0.3);
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(90deg, #8b5cf6, #22d3ee); border: none; color: #fff;
  font-weight: 600;
}
.stButton > button[kind="primary"] p,
.stButton > button[data-testid="stBaseButton-primary"] p {color: #fff;}

input, textarea {background: #111827 !important; color: #e5e7eb !important;
  border-color: rgba(255,255,255,0.12) !important;}
[data-baseweb="select"] > div {background: #111827; border: 1px solid rgba(255,255,255,0.12);
  border-radius: 10px;}
[data-baseweb="input"] {background: #111827; border: 1px solid rgba(255,255,255,0.12);
  border-radius: 10px;}
[data-baseweb="popover"], [data-baseweb="popover"] ul, [data-baseweb="menu"] {
  background: #111827 !important; color: #e5e7eb !important;}
[data-baseweb="popover"] li {background: #111827 !important; color: #e5e7eb !important;}
[data-baseweb="popover"] li:hover {background: rgba(139,92,246,0.25) !important;}

.stApp .flashcard {
  min-height: 230px; border-radius: 22px; padding: 2rem; margin: 1rem 0;
  display: flex; align-items: center; justify-content: center; text-align: center;
  font-size: 1.35rem; font-weight: 600; line-height: 1.5; color: #e5e7eb;
}
.stApp .card-q {
  background: linear-gradient(135deg, rgba(139,92,246,0.18), rgba(17,24,39,0.9));
  border: 1px solid rgba(139,92,246,0.55); box-shadow: 0 10px 40px rgba(139,92,246,0.2);
}
.stApp .card-a {
  background: linear-gradient(135deg, #7c3aed, #0891b2);
  border: 1px solid rgba(255,255,255,0.25); box-shadow: 0 10px 40px rgba(34,211,238,0.25);
  color: #ffffff;
}
.stApp .card-a * {color: #ffffff !important;}
"""
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)

MODES = {
    "💡 Explain simply": "Explain concepts in simple language with everyday analogies and short examples.",
    "📖 Detailed": "Give thorough, well-structured explanations with headings, examples and key points.",
    "📝 Quiz me": "After a brief explanation, ask 3 short quiz questions and wait for answers before revealing them.",
    "⚡ Quick summary": "Answer in at most 5 concise bullet points.",
}
SUBJECTS = ["General", "Computer Science", "Java", "DBMS", "Mathematics", "Science", "Languages"]
SUGGESTIONS = [
    "📚 Explain DBMS normalization",
    "☕ Help me understand Java OOP",
    "🧮 Teach me Big-O notation",
    "🌐 How does the internet work?",
]


def with_retry(fn):
    for attempt in range(3):
        try:
            return fn()
        except Exception as e:
            busy = "503" in str(e) or "UNAVAILABLE" in str(e)
            if busy and attempt < 2:
                time.sleep(3)
                continue
            raise


def set_pending(text):
    st.session_state.pending = text


def goto_card(step):
    n = len(st.session_state.cards)
    st.session_state.card_i = (st.session_state.card_i + step) % n
    st.session_state.show_ans = False


def flip():
    st.session_state.show_ans = not st.session_state.show_ans


def parse_cards(raw):
    txt = (raw or "").strip().replace("```json", "").replace("```", "").strip()
    data = json.loads(txt)
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                data = v
                break
    cleaned = []
    if isinstance(data, list):
        for c in data:
            if isinstance(c, dict):
                q = c.get("q", c.get("question", ""))
                a = c.get("a", c.get("answer", ""))
                if q and a:
                    cleaned.append({"q": str(q), "a": str(a)})
    if not cleaned:
        raise ValueError("No flashcards were returned. Please try again.")
    return cleaned


def reply_text(response):
    text = getattr(response, "text", None)
    if not text:
        return "No response was returned. Please try again."
    return text


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🎓 StudyMate")
    page = st.radio("Go to", ["💬 Chat", "🃏 Flashcards", "🗓️ Study plan"],
                    label_visibility="collapsed")
    st.divider()
    api_key = st.text_input("🔑 Gemini API key", type="password").strip()
    subject = st.selectbox("📚 Subject", SUBJECTS)
    mode = st.radio("🎯 Study mode", list(MODES.keys()))
    st.caption("Changing subject or mode starts a fresh chat.")
    st.divider()
    if st.button("🗑️ Clear chat"):
        st.session_state.sig = None
    if st.session_state.get("messages"):
        transcript = "\n\n".join(
            m["role"].upper() + ": " + m["content"] for m in st.session_state.messages
        )
        st.download_button("⬇️ Download chat", transcript, "study_chat.txt")

# ---------- Header ----------
hero_html = (
    '<div class="hero"><h1>StudyMate</h1>'
    "<p>Your personal AI tutor. Ask, practice and plan.</p>"
    '<span class="pill">' + html.escape(subject) + "</span>"
    '<span class="pill">' + html.escape(mode) + "</span></div>"
)
st.markdown(hero_html, unsafe_allow_html=True)

if not api_key:
    st.info("👈 Enter your Gemini API key in the sidebar to start.")
    st.stop()

# ---------- Client and chat ----------
if st.session_state.get("key_used") != api_key:
    st.session_state.client = genai.Client(api_key=api_key)
    st.session_state.key_used = api_key
    st.session_state.sig = None

client = st.session_state.client
system_prompt = (
    "You are a friendly, encouraging study tutor. Subject focus: " + subject + ". "
    + MODES[mode] + " Use markdown formatting."
)

sig = (api_key, subject, mode)
if st.session_state.get("sig") != sig:
    st.session_state.chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(system_instruction=system_prompt),
    )
    st.session_state.messages = []
    st.session_state.sig = sig

USER_ICON = ":material/person:"
BOT_ICON = ":material/smart_toy:"

# ---------- PAGE: CHAT ----------
if page == "💬 Chat":
    prompt = st.chat_input("Ask me anything about your studies...")
    if not prompt:
        prompt = st.session_state.pop("pending", None)

    if not st.session_state.messages and not prompt:
        st.markdown("#### 👋 What would you like to learn today?")
        cols = st.columns(2)
        for i, s in enumerate(SUGGESTIONS):
            cols[i % 2].button(s, key="sug" + str(i), on_click=set_pending, args=(s,))

    for msg in st.session_state.messages:
        icon = USER_ICON if msg["role"] == "user" else BOT_ICON
        with st.chat_message(msg["role"], avatar=icon):
            st.markdown(msg["content"])

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar=USER_ICON):
            st.markdown(prompt)
        with st.chat_message("assistant", avatar=BOT_ICON):
            with st.spinner("Thinking..."):
                try:
                    answer = with_retry(
                        lambda: reply_text(st.session_state.chat.send_message(prompt))
                    )
                except Exception as e:
                    answer = "Error: " + str(e)
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

# ---------- PAGE: FLASHCARDS ----------
elif page == "🃏 Flashcards":
    st.markdown("### 🃏 Flashcards")
    c1, c2 = st.columns([3, 1])
    topic = c1.text_input("Topic", placeholder="e.g. SQL joins, Java inheritance")
    count = c2.number_input("Cards", 3, 15, 6)

    if st.button("✨ Generate flashcards", type="primary"):
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.spinner("Creating cards..."):
                try:
                    def make():
                        r = client.models.generate_content(
                            model=MODEL,
                            contents=(
                                "Create " + str(count) + " study flashcards about '" + topic
                                + "' for a " + subject + " student. Return ONLY a JSON list "
                                "of objects with keys 'q' (question) and 'a' (short answer)."
                            ),
                            config=types.GenerateContentConfig(
                                response_mime_type="application/json"
                            ),
                        )
                        return parse_cards(r.text)

                    st.session_state.cards = with_retry(make)
                    st.session_state.card_i = 0
                    st.session_state.show_ans = False
                except Exception as e:
                    st.error("Could not create cards: " + str(e))

    cards = st.session_state.get("cards")
    if cards:
        i = st.session_state.card_i
        card = cards[i]
        st.progress((i + 1) / len(cards), text="Card " + str(i + 1) + " of " + str(len(cards)))
        showing = st.session_state.get("show_ans", False)
        text = html.escape(card["a"] if showing else card["q"])
        css_class = "card-a" if showing else "card-q"
        label = "ANSWER" if showing else "QUESTION"
        card_html = (
            '<div class="flashcard ' + css_class + '"><div>'
            '<small style="opacity:.65;letter-spacing:2px">' + label + "</small><br>"
            + text + "</div></div>"
        )
        st.markdown(card_html, unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        b1.button("⬅️ Previous", on_click=goto_card, args=(-1,))
        b2.button("🔄 Flip", on_click=flip)
        b3.button("Next ➡️", on_click=goto_card, args=(1,))
    else:
        st.caption("Enter a topic and generate cards to start practicing.")

# ---------- PAGE: STUDY PLAN ----------
else:
    st.markdown("### 🗓️ Study plan")
    topic = st.text_input("What do you want to learn?", placeholder="e.g. Java for exams")
    c1, c2 = st.columns(2)
    days = c1.slider("Days available", 1, 30, 7)
    hours = c2.slider("Hours per day", 1, 8, 2)

    if st.button("🚀 Build my plan", type="primary"):
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.spinner("Planning..."):
                try:
                    plan_prompt = (
                        "Create a day-by-day study plan to learn '" + topic + "' in "
                        + str(days) + " days, " + str(hours) + " hours per day. Include daily "
                        "goals, practice tasks and a final revision. Use markdown with a "
                        "heading per day."
                    )
                    st.session_state.plan = with_retry(
                        lambda: reply_text(
                            client.models.generate_content(model=MODEL, contents=plan_prompt)
                        )
                    )
                except Exception as e:
                    st.error("Could not create plan: " + str(e))

    if st.session_state.get("plan"):
        st.markdown(st.session_state.plan)
        st.download_button("⬇️ Download plan", st.session_state.plan, "study_plan.txt")