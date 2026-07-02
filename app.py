import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

from database import (
    create_tables,
    create_new_chat,
    get_chats,
    get_messages,
    save_message,
    rename_chat,
    search_chats
)

# ---------------- INIT ----------------
load_dotenv()
create_tables()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------- UI STYLE ----------------
st.markdown("""
<style>

[data-testid="stChatMessage"] {
    padding: 10px;
    border-radius: 12px;
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------
if "chat_id" not in st.session_state:
    st.session_state.chat_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- SIDEBAR ----------------
with st.sidebar:

    st.title("🤖 AI Assistant")

    # SEARCH CHATS
    search = st.text_input("🔍 Search chats")

    if search:
        chats = search_chats(search)
    else:
        chats = get_chats()

    # NEW CHAT
    if st.button("➕ New Chat"):
        chat_id = create_new_chat("New Chat")
        st.session_state.chat_id = chat_id
        st.session_state.messages = []

    st.divider()

    # CHAT LIST
    for cid, title in chats:

        col1, col2 = st.columns([3, 1])

        with col1:
            if st.button(title, key=f"open_{cid}"):
                st.session_state.chat_id = cid
                msgs = get_messages(cid)

                st.session_state.messages = [
                    {"role": r, "content": c} for r, c in msgs
                ]

        with col2:
            if st.button("✏️", key=f"edit_{cid}"):
                new_title = st.text_input(
                    "Rename",
                    key=f"rename_{cid}"
                )

                if new_title:
                    rename_chat(cid, new_title)
                    st.rerun()

    st.divider()

# ---------------- MAIN UI ----------------
st.title("Chat with AI 🤖")

# SHOW MESSAGES
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# INPUT
prompt = st.chat_input("Ask something...")

if prompt:

    # create chat if not exists
    if st.session_state.chat_id is None:
        st.session_state.chat_id = create_new_chat(prompt[:20])

    # user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    save_message(st.session_state.chat_id, "user", prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    # ---------------- GEMINI CALL ----------------
    try:
        models = client.models.list()

        model_name = None
        for m in models:
            if "flash" in m.name:
                model_name = m.name
                break

        if not model_name:
            model_name = models[0].name

        response = client.models.generate_content_stream(
            model=model_name,
            contents=prompt
        )

        answer = ""

        with st.chat_message("assistant"):
            placeholder = st.empty()

            for chunk in response:
                if chunk.text:
                    answer += chunk.text
                    placeholder.markdown(answer + "▌")

            placeholder.markdown(answer)

    except Exception as e:
        answer = f"Error: {e}"
        st.error(answer)

    # save AI message
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    save_message(st.session_state.chat_id, "assistant", answer)