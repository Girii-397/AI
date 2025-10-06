# cspell:ignore llms Ollama
from langchain_community.llms import Ollama
import streamlit as st

class TextSummarizer:
    def __init__(self):
        self.llm = None

    @st.cache_resource
    def _get_llm(_self):
        try:
            return Ollama(model="llama3")
        except Exception:
            return None

    def summarize(self, text, max_length=None):
        """Summarize the given text"""
        if not self.llm:
            self.llm = self._get_llm()
        if not self.llm:
            return "AI model not available. Please make sure Ollama is running and the model is available."
        if not text or len(text.strip()) == 0:
            return "No text provided for summarization."

        # Create prompt for summarization
        prompt = f"Please provide a concise summary of the following text:\n\n{text}\n\nSummary:"
        if max_length:
            prompt = f"Please provide a summary of the following text in about {max_length} words:\n\n{text}\n\nSummary:"

        try:
            summary = self.llm.invoke(prompt)
            return summary.strip()
        except Exception as e:
            return f"Error generating summary: {str(e)}"

def render_summarizer():
    """Render summarization interface"""
    st.title("📋 Text Summarization")

    summarizer = TextSummarizer()

    # Option to use current document or input text
    source_option = st.radio(
        "Choose text source:",
        ["Current Document", "Input Text"]
    )

    text_to_summarize = ""

    if source_option == "Current Document":
        if 'current_document' in st.session_state:
            text_to_summarize = st.session_state.current_document['text']
            st.success(f"Using current document: {st.session_state.current_document['filename']}")
            st.text_area("Document Text (preview)", f"{text_to_summarize[:500]}..." if len(text_to_summarize) > 500 else text_to_summarize, height=150, disabled=True)
        else:
            st.warning("No document loaded. Please upload a document first or choose 'Input Text'.")
            source_option = "Input Text"

    if source_option == "Input Text":
        text_to_summarize = st.text_area("Enter text to summarize:", height=200)

    # Summarization options
    col1, col2 = st.columns(2)
    with col1:
        max_words = st.number_input("Max words in summary (optional):", min_value=10, max_value=500, value=100)
    with col2:
        summarize_button = st.button("Generate Summary")

    if summarize_button:
        if text_to_summarize.strip():
            with st.spinner("Generating summary..."):
                summary = summarizer.summarize(text_to_summarize.strip(), max_words)

            st.subheader("Summary")
            st.write(summary)

            # Option to copy summary
            st.text_area("Summary (for copying)", summary, height=100)
        else:
            st.error("Please provide text to summarize.")