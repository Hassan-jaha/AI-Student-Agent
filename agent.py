import os
import re
import streamlit as st
from tools import calculator, read_pdf
from memory import init_db, save_message, load_history, clear_history, count_messages

LOCAL_MODEL = "llama3.2:1b"
CLOUD_MODELS = ["llama-3.3-70b-versatile", "openai/gpt-oss-20b", "qwen/qwen3-32b", "llama3-70b-8192"]

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Tu es AI Student Agent, un assistant pédagogique concis et précis. "
        "Réponds en français clairement et directement. "
        "Si l'étudiant demande un quiz, donne UNIQUEMENT les questions (a, b, c) sans les réponses."
    ),
}

def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            api_key = None
    if api_key:
        from groq import Groq
        return Groq(api_key=api_key)
    return None

def extract_math_expression(text: str):
    match = re.search(r"(\(?\d+(?:\.\d+)?(?:\s*[\+\-\*\/\%]\s*\(?\d+(?:\.\d+)?\)?)+)", text)
    return match.group(1).strip() if match else None

def _prepare_prompt(user_input: str, new_pdf_path: str = None):
    tool_info = None

    if new_pdf_path:
        pdf_content = read_pdf(new_pdf_path, max_chars=2500)
        tool_info = f"📄 PDF chargé : {new_pdf_path} ({len(pdf_content)} caractères)"
        enriched_prompt = f"{user_input}\n\n[Contenu PDF] :\n{pdf_content}"
    else:
        expr = extract_math_expression(user_input)
        pdf_match = re.search(r"([\w\-.]+\.pdf)\b", user_input, re.IGNORECASE)

        if expr:
            result = calculator(expr)
            tool_info = f"🧮 Calculator : {expr} = {result}"
            enriched_prompt = f"{user_input}\n[Résultat exact = {result}. Donne une réponse courte.]"
        elif pdf_match:
            fname = pdf_match.group(1).strip()
            pdf_content = read_pdf(fname, max_chars=2500)
            tool_info = f"📄 PDF lu : {fname} ({len(pdf_content)} caractères)"
            enriched_prompt = f"{user_input}\n\n[Contenu PDF] :\n{pdf_content}"
        else:
            enriched_prompt = user_input

    save_message("user", enriched_prompt)
    messages = [SYSTEM_PROMPT] + load_history(limit=6)
    return messages, tool_info

def stream_agent(user_input: str, new_pdf_path: str = None):
    messages, tool_info = _prepare_prompt(user_input, new_pdf_path=new_pdf_path)
    groq_client = get_groq_client()

    def token_generator():
        full_reply = []
        if groq_client:
            # Mode Cloud (Streamlit Cloud / Groq API)
            stream = None
            last_err = None
            for m in CLOUD_MODELS:
                try:
                    stream = groq_client.chat.completions.create(
                        model=m,
                        messages=messages,
                        temperature=0.2,
                        max_tokens=450,
                        stream=True,
                    )
                    break
                except Exception as e:
                    last_err = e
            if stream is None:
                raise last_err
            for chunk in stream:
                token = chunk.choices[0].delta.content or ""
                if token:
                    full_reply.append(token)
                    yield token
        else:
            # Mode Local (Ollama sur ton PC)
            import ollama
            stream = ollama.chat(
                model=LOCAL_MODEL,
                messages=messages,
                stream=True,
                options={"temperature": 0.2, "num_predict": 350, "num_ctx": 2048},
            )
            for chunk in stream:
                token = chunk.message.content
                if token:
                    full_reply.append(token)
                    yield token

        save_message("assistant", "".join(full_reply))

    return token_generator(), tool_info

