# cspell:ignore Ollama
import streamlit as st
import os
from pathlib import Path
from chat import render_chat_interface
from document_processor import render_document_upload
from summarizer import render_summarizer
from business_insights import render_business_insights
from task_manager import render_task_manager
from advanced_features import render_voice_interaction, render_auto_tagging, render_meeting_notes, render_report_generation

# Set page configuration
st.set_page_config(
    page_title="AI Business Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Define paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
UPLOADS_DIR = BASE_DIR / "uploads"

# Ensure directories exist
UPLOADS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Sidebar navigation
st.sidebar.title("🤖 AI Business Assistant")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Choose a feature:",
    [
        "🏠 Home",
        "💬 Conversational Chat",
        "📄 Document Upload & Q&A",
        "📊 Business Insights",
        "📝 Task Management",
        "📋 Summarization",
        "🎤 Voice Interaction",
        "🏷️ Auto Tagging",
        "📅 Meeting Notes",
        "📄 Report Generation"
    ]
)

# Main content area
if page == "🏠 Home":
    st.title("Welcome to AI Business Assistant")
    st.markdown("""
    This AI-powered assistant helps you with various business tasks:

    - **Conversational Chat**: Have natural conversations with AI
    - **Document Q&A**: Upload documents and ask questions about them
    - **Business Insights**: Analyze data and generate visualizations
    - **Task Management**: Organize and track your tasks
    - **Summarization**: Get quick summaries of long texts
    - **Voice Interaction**: Speak to the assistant (optional)
    - **Auto Tagging**: Automatically categorize documents
    - **Meeting Notes**: Generate notes from meeting transcripts
    - **Report Generation**: Create formatted reports and emails

    All processing happens locally on your machine for maximum privacy.
    """)

    st.info("💡 Tip: Make sure Ollama is running with a model like Llama3 for full functionality.")

elif page == "💬 Conversational Chat":
    render_chat_interface()

elif page == "📄 Document Upload & Q&A":
    render_document_upload()

elif page == "📊 Business Insights":
    render_business_insights()

elif page == "📝 Task Management":
    render_task_manager()

elif page == "📋 Summarization":
    render_summarizer()

elif page == "🎤 Voice Interaction":
    render_voice_interaction()

elif page == "🏷️ Auto Tagging":
    render_auto_tagging()

elif page == "📅 Meeting Notes":
    render_meeting_notes()

elif page == "📄 Report Generation":
    render_report_generation()

# Footer
#st.sidebar.markdown("---")
#st.sidebar.markdown("Built with ❤️ using Streamlit & Ollama")
