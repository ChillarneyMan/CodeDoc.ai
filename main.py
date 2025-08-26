import os
import pandas as pd
import streamlit as st
import openai
from secret import API_KEY
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAI

load_dotenv()

os.environ["OPENAI_API_KEY"] = API_KEY

openai.api_key = API_KEY

def load_comment_format_guidelines():
    """Load the comment format guidelines from the data folder."""
    try:
        with open("data/comment_format.txt", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        st.error("Could not find comment_format.txt in the data folder. Please ensure the file exists.")
        return ""
    except Exception as e:
        st.error(f"Error reading comment format file: {str(e)}")
        return ""

st.title("Code Documenter")
st.write("This is a simple code documenter that creates documentation for your code based on the UW CSE code quality guidelines.")

if "openai_model" not in st.session_state:
    st.session_state.openai_model = "gpt-4o-mini"

comment_format_guidelines = load_comment_format_guidelines()

if "messages" not in st.session_state:
    system_content = (
        "You are a code documentation assistant specializing in adding proper comments to code. "
        "The user will provide code, and you must generate well-commented code following the "
        "University of Washington CSE code quality guidelines and the specific comment format guidelines provided below. "
        "Always assume the input is source code and produce the same code with appropriate comments, docstrings, and "
        "explanations that match UW CSE standards. "
        "Do not answer general questions or respond to text that is not code. "
        "Focus on adding meaningful comments that explain the purpose, logic, and important details of the code.\n\n"
        "COMMENT FORMAT GUIDELINES:\n"
        f"{comment_format_guidelines}\n\n"
        "Remember to follow these formatting guidelines exactly when adding comments to the provided code."
    )
    
    st.session_state.messages = [
        {
            "role": "system",
            "content": system_content,
        }
    ]

for message in st.session_state.messages:
    if message["role"] != "system":  # Don't display system messages to user
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if prompt := st.chat_input("Enter your code"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        for response in openai.chat.completions.create(
            model=st.session_state.openai_model,
            messages=st.session_state.messages,
            stream=True
        ):
            delta = response.choices[0].delta
            if delta.content:
                full_response += delta.content
            message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})

with st.sidebar:
    st.header("Comment Guidelines")
    if comment_format_guidelines:
        st.text_area("Loaded Guidelines:", value=comment_format_guidelines[:500] + "..." if len(comment_format_guidelines) > 500 else comment_format_guidelines, height=200, disabled=True)
    else:
        st.warning("No comment guidelines loaded")













