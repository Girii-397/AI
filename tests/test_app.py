# cspell:ignore RAGQA
import pytest  # type: ignore
import sys
import os

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_imports():
    """Test that all modules can be imported"""
    try:
        from chat import ChatAssistant  # type: ignore
        from document_processor import DocumentProcessor  # type: ignore
        from rag_qa import RAGQASystem  # type: ignore
        from summarizer import TextSummarizer  # type: ignore
        from business_insights import BusinessInsights  # type: ignore
        from task_manager import TaskManager  # type: ignore
        from advanced_features import render_voice_interaction  # type: ignore
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")

def test_chat_assistant_init():
    """Test ChatAssistant initialization"""
    from chat import ChatAssistant  # type: ignore
    assistant = ChatAssistant()
    assert assistant.llm is not None
    assert assistant.memory is not None

def test_document_processor_init():
    """Test DocumentProcessor initialization"""
    from document_processor import DocumentProcessor  # type: ignore
    processor = DocumentProcessor("test_uploads")
    assert processor.upload_dir.exists()

def test_task_manager_init():
    """Test TaskManager initialization"""
    from task_manager import TaskManager  # type: ignore
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False) as f:
        manager = TaskManager(f.name)
        assert manager.db_path == f.name
        os.unlink(f.name)

if __name__ == "__main__":
    test_imports()
    test_chat_assistant_init()
    test_document_processor_init()
    test_task_manager_init()
    print("All basic tests passed!")