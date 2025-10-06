# cspell:ignore llms Ollama vectorstores FAISS RAGQA vectorstore
import streamlit as st
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain_core.documents import Document
import os
from pathlib import Path

class RAGQASystem:
    def __init__(self):
        self.llm = None
        self.embeddings = None
        self.vectorstore = None
        self.qa_chain = None

    @st.cache_resource
    def _get_llm(_self):
        try:
            return Ollama(model="llama3")
        except Exception:
            return None

    @st.cache_resource
    def _get_embeddings(_self):
        try:
            return OllamaEmbeddings(model="llama3")
        except Exception:
            return None

    def load_document(self, text, filename="document"):
        """Load and process document text for Q&A"""
        if not self.llm:
            self.llm = self._get_llm()
        if not self.embeddings:
            self.embeddings = self._get_embeddings()
        if not self.embeddings or not self.llm:
            return 0  # Indicate failure

        # Create document
        doc = Document(page_content=text, metadata={"source": filename})

        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        chunks = text_splitter.split_documents([doc])

        # Create vector store
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)

        # Create QA chain
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
            return_source_documents=True
        )

        return len(chunks)

    def ask_question(self, question):
        """Ask a question about the loaded document"""
        if not self.qa_chain:
            return "No document loaded. Please upload and process a document first."

        try:
            result = self.qa_chain({"query": question})
            answer = result["result"]
            sources = result["source_documents"]
            return self._format_response(answer, sources)
        except Exception as e:
            return f"Error processing question: {str(e)}"

    def _format_response(self, answer, sources):
        """Format the response with answer and sources"""
        sources_text = "\n".join(
            f"{i}. {source.page_content[:200]}{'...' if len(source.page_content) > 200 else ''}"
            for i, source in enumerate(sources, 1)
        )
        return f"**Answer:** {answer}\n\n**Sources:**\n{sources_text}"

def render_qa_interface():
    """Render Q&A interface for documents"""
    import streamlit as st

    st.subheader("📖 Document Q&A")

    # Check if document is loaded
    if 'current_document' not in st.session_state:
        st.warning("Please upload and process a document first.")
        return

    # Initialize RAG system
    if 'rag_system' not in st.session_state:
        st.session_state.rag_system = RAGQASystem()

    # Load document if not already loaded
    if st.session_state.rag_system.vectorstore is None:
        with st.spinner("Building knowledge base..."):
            doc = st.session_state.current_document
            chunks = st.session_state.rag_system.load_document(doc['text'], doc['filename'])
        st.success(f"Knowledge base built with {chunks} text chunks.")

    # Q&A interface
    with st.form(key='qa_form'):
        question = st.text_input("Ask a question about the document:")
        submit_button = st.form_submit_button("Ask")

        if submit_button and question.strip():
            with st.spinner("Searching and generating answer..."):
                answer = st.session_state.rag_system.ask_question(question.strip())

            st.markdown(answer)

    # Clear knowledge base
    if st.button("Clear Knowledge Base"):
        st.session_state.rag_system = RAGQASystem()
        st.rerun()