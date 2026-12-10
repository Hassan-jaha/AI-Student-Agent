import os
import streamlit as st
from agent import stream_agent
from memory import init_db, load_history, clear_history, count_messages

st.set_page_config(page_title="AI Student Agent", page_icon="🎓", layout="centered")
init_db()

if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()

st.title("🎓 AI Student Agent (Fast Local LLM)")
st.caption("Propulsé par Ollama (Llama 3.2:1B) • Streaming • Outils • Mémoire SQLite")

with st.sidebar:
    st.header("🧰 Outils & Mémoire")
    uploaded_file = st.file_uploader("Charger un cours ou CV (PDF)", type=["pdf"])
    new_pdf_path = None

    if uploaded_file is not None:
        os.makedirs("uploads", exist_ok=True)
        saved_path = os.path.join("uploads", uploaded_file.name)
        with open(saved_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if uploaded_file.name not in st.session_state.processed_files:
            new_pdf_path = saved_path
            st.success(f"Fichier prêt : {uploaded_file.name}")
        else:
            st.info(f"Déjà en mémoire : {uploaded_file.name}")

    st.divider()
    st.write(f"💾 **Messages en mémoire :** {count_messages()}")
    if st.button("🗑️ Effacer la mémoire SQLite", use_container_width=True):
        clear_history()
        st.session_state.processed_files.clear()
        st.rerun()

for msg in load_history(limit=15):
    display_text = msg["content"].split("\n[")[0].strip()
    with st.chat_message(msg["role"]):
        st.markdown(display_text)

if prompt := st.chat_input("Pose ta question, demande un calcul ou analyse un PDF..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        token_gen, tool_info = stream_agent(prompt, new_pdf_path=new_pdf_path)
        if new_pdf_path and uploaded_file is not None:
            st.session_state.processed_files.add(uploaded_file.name)
        if tool_info:
            st.info(tool_info)

        # Streaming pur Python sans déclencher pandas
        placeholder = st.empty()
        full_response = ""
        for token in token_gen:
            full_response += token
            placeholder.markdown(full_response + "▌")
        placeholder.markdown(full_response)
