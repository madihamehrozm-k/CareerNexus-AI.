import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

import database as db


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CareerNexus AI",
    page_icon="🚀",
    layout="wide"
)


# ==========================================
# GROQ API CONFIGURATION
# ==========================================

load_dotenv()

# First check local environment variable
API_KEY = os.getenv("GROQ_API_KEY")

# Check Streamlit Cloud Secrets
try:
    API_KEY = st.secrets.get("GROQ_API_KEY", API_KEY)
except Exception:
    pass

MODEL_NAME = "openai/gpt-oss-20b"

client = None

if API_KEY:
    client = OpenAI(
        api_key=API_KEY,
        base_url="https://api.groq.com/openai/v1"
    )


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

db.create_tables()

if "chat_id" not in st.session_state:
    st.session_state.chat_id = None


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: white;
    color: black;
}

section[data-testid="stSidebar"] {
    background-color: #f5f5f5;
}

h1, h2, h3, p, label {
    color: black;
}

.stChatMessage {
    background-color: white;
    border: 1px solid #eeeeee;
    border-radius: 12px;
}

.stChatInput textarea {
    color: black;
}

div.stButton > button {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are CareerNexus AI, a professional career guidance chatbot.

Tagline: Connecting Talent with Opportunities.

Help students and job seekers with:

1. Career recommendations.
2. Resume creation and improvement.
3. Interview preparation.
4. Mock interviews.
5. Skill gap analysis.
6. Career roadmaps.
7. Education and course guidance.
8. Job and internship preparation.
9. Professional development.

Give accurate, clear, friendly and practical answers.

Use simple English.

Do not claim to search live job listings unless a live
job search feature is actually available.
"""


# ==========================================
# GET AI RESPONSE
# ==========================================

def get_ai_response(chat_id):

    if client is None:
        return (
            "Groq API key not found. "
            "Please add GROQ_API_KEY in Streamlit Secrets "
            "or your local .env file."
        )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    previous_messages = db.get_messages(chat_id)

    for message in previous_messages:

        messages.append({
            "role": message["role"],
            "content": message["content"]
        })

    try:

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=1500
        )

        answer = response.choices[0].message.content

        return answer or "Sorry, I could not generate a response."

    except Exception as e:

        error = str(e)

        if "401" in error:
            return (
                "Authentication failed. "
                "Please check your Groq API key."
            )

        elif "429" in error:
            return (
                "API rate limit reached. "
                "Please wait and try again."
            )

        elif "model" in error.lower():
            return (
                "The selected AI model may be unavailable. "
                "Please check the model in Groq Console."
            )

        else:
            return f"Something went wrong: {error}"


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🚀 CareerNexus AI")

    st.caption("Connecting Talent with Opportunities.")

    st.divider()

    # NEW CHAT BUTTON

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.chat_id = db.create_chat("New Chat")
        st.rerun()

    st.divider()

    # RECENT CONVERSATIONS

    st.subheader("Recent Conversations")

    chats = db.get_chats()

    for chat in chats:

        if st.button(
            chat["title"],
            key=f"chat_{chat['id']}",
            use_container_width=True
        ):

            st.session_state.chat_id = chat["id"]
            st.rerun()

    st.divider()

    st.caption("Your AI Career Assistant")


# ==========================================
# MAIN HEADER
# ==========================================

st.title("🚀 CareerNexus AI")

st.caption("Connecting Talent with Opportunities.")

st.divider()


# ==========================================
# CREATE OR LOAD CHAT
# ==========================================

if st.session_state.chat_id is None:

    chats = db.get_chats()

    if chats:
        st.session_state.chat_id = chats[0]["id"]

    else:
        st.session_state.chat_id = db.create_chat("New Chat")


# ==========================================
# WELCOME SCREEN
# ==========================================

messages = db.get_messages(st.session_state.chat_id)

if not messages:

    st.markdown(
        "<h2 style='text-align:center;'>"
        "Welcome to CareerNexus AI 👋"
        "</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Your journey towards a successful career starts here."
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🎯 Explore Career Options",
            use_container_width=True
        ):

            st.session_state.prompt = (
                "Suggest suitable career options for me."
            )
            st.rerun()

        if st.button(
            "📄 Improve My Resume",
            use_container_width=True
        ):

            st.session_state.prompt = (
                "Help me create a professional resume."
            )
            st.rerun()

    with col2:

        if st.button(
            "🎤 Prepare for Interviews",
            use_container_width=True
        ):

            st.session_state.prompt = (
                "Help me prepare for a job interview."
            )
            st.rerun()

        if st.button(
            "🗺️ Create Career Roadmap",
            use_container_width=True
        ):

            st.session_state.prompt = (
                "Create a career roadmap for me."
            )
            st.rerun()


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

messages = db.get_messages(st.session_state.chat_id)

for message in messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

prompt = st.chat_input(
    "Ask CareerNexus AI anything..."
)

if "prompt" in st.session_state:

    prompt = st.session_state.prompt
    del st.session_state.prompt


# ==========================================
# PROCESS USER MESSAGE
# ==========================================

if prompt:

    chat_id = st.session_state.chat_id

    # SAVE USER MESSAGE

    db.save_message(
        chat_id,
        "user",
        prompt
    )

    # UPDATE CHAT TITLE

    current_messages = db.get_messages(chat_id)

    if len(current_messages) == 1:

        title = prompt[:35]

        if len(prompt) > 35:
            title += "..."

        db.update_chat_title(chat_id, title)

    # DISPLAY USER MESSAGE

    with st.chat_message("user"):
        st.markdown(prompt)

    # GENERATE AI RESPONSE

    with st.chat_message("assistant"):

        with st.spinner("CareerNexus AI is thinking..."):

            answer = get_ai_response(chat_id)

        st.markdown(answer)

    # SAVE AI RESPONSE

    db.save_message(
        chat_id,
        "assistant",
        answer
    )

    st.rerun()
