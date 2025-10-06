import streamlit as st
# cspell:ignore pyttsx3 keybert llms Ollama keyphrase ngram selectbox
import pyttsx3  # type: ignore
import speech_recognition as sr  # type: ignore
from keybert import KeyBERT  # type: ignore
from langchain_community.llms import Ollama
from jinja2 import Template
import re

# Initialize models lazily
@st.cache_resource
def _get_llm():
    try:
        return Ollama(model="llama3")
    except Exception:
        return None

@st.cache_resource
def _get_kw_model():
    try:
        return KeyBERT()
    except Exception:
        return None

def get_llm():
    return _get_llm()

def get_kw_model():
    return _get_kw_model()
def _extract_keywords(input_text, kw_model):
    if not kw_model:
        return []
    return kw_model.extract_keywords(input_text, keyphrase_ngram_range=(1, 2), top_n=10)
def _display_keywords(keywords, kw_model):
    if not kw_model:
        return
    st.subheader("Extracted Keywords:")
    for keyword, score in keywords:
        st.write(f"• {keyword} (score: {score:.3f})")
def _process_keywords(input_text, kw_model):
    """Process and display keywords and categories"""
    keywords = _extract_keywords(input_text, kw_model)
    _display_keywords(keywords, kw_model)

    # Simple categorization - optimized with set lookup
    category_keywords = {
        "Meeting": ['meeting', 'agenda', 'minutes'],
        "Report": ['report', 'analysis', 'summary'],
        "Communication": ['email', 'message', 'communication'],
        "Finance": ['finance', 'budget', 'cost']
    }
    if (text_lower := input_text.lower()):
        categories = [cat for cat, keywords in category_keywords.items() if any(word in text_lower for word in keywords)]
    else:
        categories = []

    if categories:
        st.subheader("Suggested Categories:")
        for cat in categories:
            st.write(f"• {cat}")
    else:
        st.write("No specific categories detected.")

def render_voice_interaction():
    """Render voice interaction interface"""
    st.title("🎤 Voice Interaction")

    st.markdown("Convert speech to text and text to speech.")

    # Text to Speech
    st.subheader("🔊 Text to Speech")
    tts_text = st.text_area("Enter text to speak:", height=100)
    if st.button("Speak"):
        if tts_text.strip():
            try:
                engine = pyttsx3.init()
                engine.say(tts_text)
                engine.runAndWait()
                st.success("Text spoken!")
            except Exception as e:
                st.error(f"TTS Error: {str(e)}")
        else:
            st.warning("Please enter text to speak.")

    # Speech to Text
    st.subheader("🎙️ Speech to Text")
    if st.button("Record Audio (5 seconds)"):
        try:
            r = sr.Recognizer()
            with sr.Microphone() as source:
                st.info("Recording... Speak now!")
                audio = r.listen(source, timeout=5)
                st.success("Recording complete!")

                text = r.recognize_google(audio)
                st.text_area("Recognized Text:", text, height=100)
        except sr.RequestError:
            st.error("Could not request results from Google Speech Recognition service")
        except sr.UnknownValueError:
            st.error("Could not understand audio")
        except Exception as e:
            st.error(f"STT Error: {str(e)}")

def render_auto_tagging():
    """Render auto tagging interface"""
    st.title("🏷️ Auto Tagging")

    st.markdown("Automatically extract keywords and categorize documents.")

    kw_model = get_kw_model()
    if not kw_model:
        st.error("Keyword extraction model not available.")
        return

    input_text = st.text_area("Enter text to analyze:", height=200)

    if st.button("Extract Keywords"):
        if input_text.strip():
            try:
                _process_keywords(input_text, kw_model)
            except Exception as e:
                st.error(f"Error extracting keywords: {str(e)}")
        else:
            st.warning("Please enter text to analyze.")

def render_meeting_notes():
    """Render meeting notes generator"""
    st.title("📅 Meeting Notes Generator")

    st.markdown("Generate structured notes from meeting transcripts.")

    llm = get_llm()
    if not llm:
        st.error("AI model not available. Please make sure Ollama is running and the model is available.")
        return

    transcript = st.text_area("Paste meeting transcript:", height=300)

    if st.button("Generate Notes"):
        if transcript.strip():
            try:
                prompt = f"""
                Generate structured meeting notes from the following transcript.
                Include: Key Discussion Points, Decisions Made, Action Items, and Next Steps.

                Transcript:
                {transcript}

                Format the output as:
                ## Key Discussion Points
                ## Decisions Made
                ## Action Items
                ## Next Steps
                """

                notes = llm.invoke(prompt)
                st.subheader("Generated Meeting Notes:")
                st.markdown(notes)

            except Exception as e:
                st.error(f"Error generating notes: {str(e)}")
        else:
            st.warning("Please enter a meeting transcript.")

def render_report_generation():
    """Render report generation interface"""
    st.title("📄 Report/Email Draft Generator")

    st.markdown("Generate formatted reports and email drafts.")

    llm = get_llm()
    if not llm:
        st.error("AI model not available. Please make sure Ollama is running and the model is available.")
        return

    template_type = st.selectbox("Template Type:", ["Business Report", "Email Draft", "Project Update"])

    # Template inputs
    if template_type == "Business Report":
        title = st.text_input("Report Title:")
        executive_summary = st.text_area("Executive Summary:")
        key_findings = st.text_area("Key Findings:")
        recommendations = st.text_area("Recommendations:")

        if st.button("Generate Report"):
            template = Template("""
# {{ title }}

## Executive Summary
{{ executive_summary }}

## Key Findings
{{ key_findings }}

## Recommendations
{{ recommendations }}

---
Generated by AI Business Assistant
            """)

            report = template.render(
                title=title,
                executive_summary=executive_summary,
                key_findings=key_findings,
                recommendations=recommendations
            )

            st.subheader("Generated Report:")
            st.markdown(report)

            st.download_button(
                label="Download as Markdown",
                data=report,
                file_name=f"{title.lower().replace(' ', '_')}_report.md",
                mime="text/markdown"
            )

    elif template_type == "Email Draft":
        recipient = st.text_input("Recipient:")
        subject = st.text_input("Subject:")
        body = st.text_area("Email Body:")

        if st.button("Generate Email"):
            template = Template("""
Subject: {{ subject }}

Dear {{ recipient }},

{{ body }}

Best regards,
[Your Name]
AI Business Assistant
            """)

            email = template.render(
                recipient=recipient,
                subject=subject,
                body=body
            )

            st.subheader("Generated Email:")
            st.code(email, language="text")

            st.download_button(
                label="Download Email",
                data=email,
                file_name=f"{subject.lower().replace(' ', '_')}_email.txt",
                mime="text/plain"
            )

    elif template_type == "Project Update":
        project_name = st.text_input("Project Name:")
        status = st.selectbox("Status:", ["On Track", "At Risk", "Delayed", "Completed"])
        progress = st.slider("Progress (%):", 0, 100, 50)
        next_steps = st.text_area("Next Steps:")

        if st.button("Generate Update"):
            template = Template("""
# Project Update: {{ project_name }}

## Status: {{ status }}
## Progress: {{ progress }}%

## Next Steps
{{ next_steps }}

---
Generated by AI Business Assistant
            """)

            update = template.render(
                project_name=project_name,
                status=status,
                progress=progress,
                next_steps=next_steps
            )

            st.subheader("Generated Project Update:")
            st.markdown(update)