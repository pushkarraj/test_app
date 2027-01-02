"""Simple chat UI — sends each message to the API gateway's /chat and shows the reply."""
import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")

st.title("Modular GenAI — Chat")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Ask something..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    try:
        r = requests.post(f"{API_URL}/chat", json={"user_input": prompt}, timeout=90)
        reply = r.json().get("response") or r.json().get("error", "no response")
    except requests.RequestException as e:
        reply = f"API unreachable: {e}"

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)
