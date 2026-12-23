"""Web UI: type or speak; spoken questions get spoken answers."""
import os, tempfile
import gradio as gr
from gtts import gTTS
from groq import Groq
from .agent import ask
from .guardrails import redact

def text_chat(q):
    return ask(q) if q.strip() else ""

def voice_chat(path):
    if not path:
        return "", "", None
    with open(path, "rb") as f:
        q = Groq().audio.transcriptions.create(
            model=os.getenv("STT_MODEL", "whisper-large-v3-turbo"),
            file=(os.path.basename(path), f.read())).text
    answer = ask(q)  # same guardrails as text
    out = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False).name
    gTTS(answer).save(out)
    return redact(q), answer, out

with gr.Blocks(title="HR/IT Helpdesk") as demo:
    gr.Markdown("# HR/IT Helpdesk")
    mic = gr.Audio(sources=["microphone"], type="filepath", label="Speak")
    q = gr.Textbox(label="Question (type, or see what was heard)")
    a = gr.Textbox(label="Answer")
    speech = gr.Audio(label="Spoken answer", autoplay=True)
    q.submit(text_chat, q, a)
    mic.stop_recording(voice_chat, mic, [q, a, speech])

if __name__ == "__main__":
    demo.launch(server_name=os.getenv("HOST", "0.0.0.0"), server_port=7860)
