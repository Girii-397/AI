# cspell:ignore llms Ollama
import streamlit as st
from langchain_community.llms import Ollama
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
import sqlite3
from datetime import datetime
import os

class ChatAssistant:
    def __init__(self):
        self.llm = None
        self.memory = None
        self.chain = None
        self.db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chat_history.db')
        self.init_db()

    @st.cache_resource
    def _get_llm(_self):
        try:
            return Ollama(model="llama3")
        except Exception:
            return None

    def init_db(self):
        """Initialize SQLite database for chat history"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    user_message TEXT,
                    ai_response TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

    def save_message(self, session_id, user_message, ai_response):
        """Save chat message to database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                'INSERT INTO chat_history (session_id, user_message, ai_response) VALUES (?, ?, ?)',
                (session_id, user_message, ai_response)
            )

    def load_history(self, session_id):
        """Load chat history for a session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                'SELECT user_message, ai_response FROM chat_history WHERE session_id = ? ORDER BY timestamp',
                (session_id,)
            )
            return cursor.fetchall()

    def get_response(self, user_input, session_id):
        """Get AI response and save to history"""
        if not self.llm:
            self.llm = self._get_llm()
        if not self.llm:
            return "AI model not available. Please make sure Ollama is running and the model is available."

        if not self.memory:
            self.memory = ConversationBufferMemory()
        if not self.chain:
            self.chain = ConversationChain(
                llm=self.llm,
                memory=self.memory,
                verbose=False
            )

        try:
            response = self.chain.predict(input=user_input)
            self.save_message(session_id, user_input, response)
            return response
        except Exception as e:
            return f"Error: {str(e)}. Please make sure Ollama is running and the model is available."

def _display_message(user_msg, ai_msg):
    """Display a chat message pair"""
    st.markdown(f"**You:** {user_msg}")
    st.markdown(f"**AI:** {ai_msg}")
    st.markdown("---")

def render_chat_interface():
    """Render the chat interface in Streamlit"""
    st.title("💬 Conversational Chat")

    # Initialize chat assistant in session state
    if 'chat_assistant' not in st.session_state:
        st.session_state.chat_assistant = ChatAssistant()

    if 'session_id' not in st.session_state:
        st.session_state.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Load existing chat history
    chat_history = st.session_state.chat_assistant.load_history(st.session_state.session_id)

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for user_msg, ai_msg in chat_history:
            _display_message(user_msg, ai_msg)

    # Chat input
    with st.form(key='chat_form'):
        user_input = st.text_area("Type your message:", height=100)
        submit_button = st.form_submit_button("Send")

        if submit_button and user_input.strip():
            with st.spinner("Thinking..."):
                response = st.session_state.chat_assistant.get_response(user_input.strip(), st.session_state.session_id)

            # Display the new message
            _display_message(user_input, response)

            # Rerun to update the chat history display
            st.rerun()

    # Clear chat button
    if st.button("Clear Chat History"):
        with sqlite3.connect(st.session_state.chat_assistant.db_path) as conn:
            conn.execute('DELETE FROM chat_history WHERE session_id = ?', (st.session_state.session_id,))
        st.session_state.chat_assistant.memory.clear()
        st.rerun()

    # Session info
    st.sidebar.markdown("### Session Info")
    st.sidebar.write(f"Session ID: {st.session_state.session_id}")
    st.sidebar.write(f"Messages in history: {len(chat_history)}")