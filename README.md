<!-- cspell:ignore Streamlit Ollama ollama streamlit Procfile buildpack -->
# AI-Powered Business Assistant

A comprehensive AI assistant built with Streamlit, LangChain, and Ollama for offline business productivity enhancement.

## Features

- **Conversational Chat**: Natural language interaction with context-aware responses
- **Document Upload & Q&A**: Upload PDFs, DOCX, TXT, CSV files and ask questions about them
- **Memory**: Persistent chat history and session management
- **Summarization**: Quick summarization of documents and texts
- **Business Insights**: Data analysis and visualization from CSV/Excel files
- **Task Management**: Add, manage, and track tasks and reminders
- **Offline Operation**: Runs entirely on local machine with no cloud dependencies

## Prerequisites

- Python 3.8+ (tested with Python 3.13)
- Internet connection for API calls and package downloads
- Microphone access for STT features (optional)

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```
   **Note for Windows Users**: If PyAudio installation fails, download the appropriate wheel from https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio and install manually:
   ```
   pip install PyAudio-0.2.14-cp313-cp313-win_amd64.whl
   ```
4. Set up API keys for LangChain, OpenAI, or other services as required by your configuration (e.g., `export OPENAI_API_KEY=your_key_here`)
5. Run the application:
   ```
   streamlit run src/app.py
   ```

## Usage

1. Run the application: `streamlit run src/app.py`
2. Open the web interface in your browser (default: http://localhost:8501)
3. Navigate through features using the sidebar:

### Feature Guide

- **Conversational Chat**: Have natural conversations with AI, with persistent memory
- **Document Upload & Q&A**: Upload documents and ask questions about their content
- **Business Insights**: Analyze CSV/Excel data with visualizations and KPIs
- **Task Management**: Create, manage, and track tasks with due dates
- **Summarization**: Generate summaries of documents or text inputs
- **Voice Interaction**: Convert speech to text and text to speech
- **Auto Tagging**: Extract keywords and categorize content
- **Meeting Notes**: Generate structured notes from meeting transcripts
- **Report Generation**: Create formatted reports and email drafts

### Data Storage

- Chat history and tasks are stored locally in SQLite databases
- Uploaded files are temporarily stored in the `uploads/` directory
- Vector embeddings for documents are stored in `models/`
- All data remains on your local machine for privacy

## Project Structure

- `src/`: Source code
- `data/`: Sample data files
- `docs/`: Documentation
- `models/`: Vector embeddings and model data
- `uploads/`: Temporary uploaded files
- `tests/`: Unit tests

## Deployment

### Local Development
```
streamlit run src/app.py
```
Or:
```
python -m streamlit run src/app.py
```

### Headless Mode (for servers without display)
```
streamlit run src/app.py --server.headless true
```

### Custom Port
```
streamlit run src/app.py --server.port 8502
```

### Cloud Deployment Options

**Streamlit Cloud**:
1. Push code to GitHub.
2. Connect repository to Streamlit Cloud.
3. Set environment variables in the dashboard.
4. Deploy.

**Heroku**:
1. Create `Procfile`:
   ```
   web: streamlit run src/app.py --server.port $PORT --server.headless true
   ```
2. Set the buildpack to Python.
3. Deploy via Heroku CLI or Git.

**Docker**:
Create `Dockerfile`:
```
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "src/app.py", "--server.headless", "true", "--server.port", "8501"]
```

**AWS/Azure/GCP**:
- Use containerized deployment or VM with the above setup.
- Ensure firewall allows port 8501.

## Security

This application can run offline but may require API keys for certain features. All data processing happens locally unless configured otherwise. Uploaded files are temporarily stored and not transmitted externally by default.