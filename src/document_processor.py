# cspell:ignore fitz docx2txt getbuffer
import os
import fitz  # type: ignore  # PyMuPDF
import docx2txt  # type: ignore
import pandas as pd
import streamlit as st
from pathlib import Path
from rag_qa import render_qa_interface

class DocumentProcessor:
    def __init__(self, upload_dir):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(exist_ok=True)

    def process_uploaded_file(self, uploaded_file):
        """Process uploaded file and return extracted text and metadata"""
        file_path = self.upload_dir / uploaded_file.name

        # Save uploaded file
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Extract text based on file type
        file_extension = uploaded_file.name.split('.')[-1].lower()

        try:
            if file_extension == 'pdf':
                text = self._extract_pdf_text(file_path)
            elif file_extension in ['docx', 'doc']:
                text = self._extract_docx_text(file_path)
            elif file_extension == 'txt':
                text = self._extract_txt_text(file_path)
            elif file_extension == 'csv':
                text, df = self._extract_csv_text(file_path)
                return text, {'type': 'csv', 'dataframe': df, 'path': str(file_path)}
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")

            return text, {'type': file_extension, 'path': str(file_path)}

        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            return None, None

    def _extract_pdf_text(self, file_path):
        """Extract text from PDF file"""
        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
        return text

    def _extract_docx_text(self, file_path):
        """Extract text from DOCX file"""
        return docx2txt.process(file_path)

    def _extract_txt_text(self, file_path):
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _extract_csv_text(self, file_path):
        """Extract text from CSV file and return both text and dataframe"""
        df = pd.read_csv(file_path)
        text = f"CSV File: {file_path.name}\n\nColumns: {', '.join(df.columns)}\n\n"
        text += f"Shape: {df.shape[0]} rows × {df.shape[1]} columns\n\n"
        text += "First 5 rows:\n" + str(df.head())
        return text, df

def render_document_upload():
    """Render document upload interface"""
    st.title("📄 Document Upload & Processing")

    processor = DocumentProcessor("uploads")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'docx', 'txt', 'csv'],
        help="Upload PDF, DOCX, TXT, or CSV files for processing"
    )

    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")

        if st.button("Process Document"):
            with st.spinner("Processing document..."):
                text, metadata = processor.process_uploaded_file(uploaded_file)

            if text:
                st.subheader("Extracted Text")
                st.text_area("Document Content", text, height=300, disabled=True)

                if metadata and metadata.get('type') == 'csv':
                    st.subheader("Data Preview")
                    st.dataframe(metadata['dataframe'])

                # Store in session state for Q&A
                st.session_state.current_document = {
                    'text': text,
                    'metadata': metadata,
                    'filename': uploaded_file.name
                }

                st.success("Document processed successfully! You can now ask questions about it.")
            else:
                st.error("Failed to process the document.")

    # Display current document if available
if 'current_document' in st.session_state:
    st.subheader("Current Document")
    st.write(f"**File:** {st.session_state.current_document['filename']}")
    if st.button("Clear Current Document"):
        del st.session_state.current_document
        if 'rag_system' in st.session_state:
            del st.session_state.rag_system
        st.rerun()

# Q&A Section
render_qa_interface()