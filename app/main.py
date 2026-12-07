import gradio as gr
import requests
from fastapi import FastAPI

# Local Ollama server endpoint and the model chosen for this assistant
LOCAL_OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5-coder:1.5b"

# System prompt that turns the model into a specialized coding assistant
SYSTEM_PROMPT = (
    "You are a helpful coding assistant. "
    "Answer with clean, correct, well-commented code, "
    "followed by a short explanation of how it works."
)


def generate_code(prompt: str):
    if not prompt:
        return "Please enter a prompt."
    try:
        data = {
            "model": MODEL_NAME,
            "system": SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.1},
        }  # This constructs the JSON payload
        response = requests.post(LOCAL_OLLAMA_ENDPOINT, json=data, timeout=600)
        response.raise_for_status()
        return response.json().get("response", "No response found.")
    except Exception as e:
        return f"An error occurred: {str(e)}"


gui = gr.Interface(
    fn=generate_code,
    inputs=gr.Textbox(
        lines=5,
        label="Describe the code you need",
        placeholder="e.g. Write a Python function that ...",
    ),
    outputs=gr.Textbox(lines=20, label="Generated Code", show_copy_button=True),
    title="Local AI Coding Assistant",
    description=f"A coding assistant that runs entirely on your machine using Ollama ({MODEL_NAME}).",
    examples=[
        ["Write a Python function that checks if a string is a palindrome."],
        ["Write a Python function that returns the factorial of a number using recursion."],
        ["Write a JavaScript function that removes duplicates from an array."],
    ],
)

app = FastAPI(title="Local AI Coding Assistant API")
app = gr.mount_gradio_app(app, gui, path="/")

# Run with: uvicorn app.main:app --reload