import os
import sys
import streamlit as st

# Project root ko Python path me add karo
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Imports
from run.main import ingest_repo
from src.retriever.retrieval_pipeline import RetrievalPipeline
from src.llm.prompt_builder import PromptBuilder
from src.llm.answer import AnswerGenerator


# Page Config
st.set_page_config(page_title="GitHub Repo AI Assistant", layout="wide")
st.title("GitHub Repo AI Assistant")


# Session State Init
if "bot" not in st.session_state:
    st.session_state.bot = None

if "prompt_builder" not in st.session_state:
    st.session_state.prompt_builder = PromptBuilder()

if "llm" not in st.session_state:
    st.session_state.llm = AnswerGenerator()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "repo_ready" not in st.session_state:
    st.session_state.repo_ready = False


# Ingest Section
st.subheader("1) Ingest Repository")

repo_url = st.text_input(
    "GitHub repo URL",
    placeholder="https://github.com/owner/repo"
)

col_ingest, col_clear = st.columns(2)

with col_ingest:
    if st.button("Ingest Repo"):
        if not repo_url.strip():
            st.warning("Please enter a GitHub repo URL.")
        else:
            with st.spinner("Processing repository..."):
                try:
                    result = ingest_repo(repo_url)
                    st.session_state.repo_ready = True
                    st.session_state.bot = None

                    st.success(
                        f"Ingest complete | "
                        f"Repo: {result.get('repo_name')} | "
                        f"Chunks: {result.get('total_chunks')} | "
                        f"Stored: {result.get('stored_points')}"
                    )

                except Exception as e:
                    st.error(f"Ingestion failed: {str(e)}")


with col_clear:
    if st.button("Clear Memory"):
        try:
            st.session_state.bot.clear_memory()
        except:
            pass

        st.session_state.chat_history = []
        st.success("Memory cleared.")


# Chat Section
st.divider()
st.subheader("2) Chat")

if not st.session_state.repo_ready:
    st.info("First ingest a repository.")


# Old Chat Render
for turn in st.session_state.chat_history:
    with st.chat_message("user"):
        st.markdown(turn["question"])

    with st.chat_message("assistant"):
        st.markdown(turn["answer"])

        if turn["sources"]:
            st.markdown("**Sources**")
            shown = set()

            for item in turn["sources"]:
                key = (item.get("file_path"), item.get("name"))

                if key in shown:
                    continue

                shown.add(key)

                st.markdown(
                    f"- {item.get('file_path')} :: {item.get('name')}"
                )


# Input
question = st.chat_input(
    "Ask your question about the repository..."
)

if question:
    if not st.session_state.repo_ready:
        st.warning("Please ingest a repository first.")

    else:
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                if st.session_state.bot is None:
                    st.session_state.bot = RetrievalPipeline()

                response = st.session_state.bot.ask(question)
                results = response.get("results", [])

                if not results:
                    answer_text = "No relevant context found."
                    sources = []

                else:
                    prompt = st.session_state.prompt_builder.build(
                        question,
                        results
                    )

                    answer_text = st.session_state.llm.generate(prompt)
                    sources = results

                st.markdown(answer_text)

                if sources:
                    st.markdown("**Sources**")

                    shown = set()

                    for item in sources:
                        key = (item.get("file_path"), item.get("name"))

                        if key in shown:
                            continue

                        shown.add(key)

                        st.markdown(
                            f"- {item.get('file_path')} :: {item.get('name')}"
                        )

                st.session_state.chat_history.append(
                    {
                        "question": question,
                        "answer": answer_text,
                        "sources": sources
                    }
                )

            except Exception as e:
                st.error(f"Chat failed: {str(e)}")