import os
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

API_KEY = os.getenv("OPENAI_API_KEY")
API_URL = "https://api.openai.com/v1/responses"

app = FastAPI()

# Allow calls from your Chrome extension + local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # you can tighten this later if you want
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptRequest(BaseModel):
    prompt: str


class PromptResponse(BaseModel):
    reply: str


def call_openai(prompt: str) -> str:
    if not API_KEY:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "X-Client-Info": "MyGPTWrapper/0.1 FastAPI",
    }

    payload = {
        "model": "gpt-4.1-mini",
        "input": prompt,
    }

    resp = requests.post(API_URL, headers=headers, json=payload)
    if resp.status_code != 200:
        raise RuntimeError(f"OpenAI error {resp.status_code}: {resp.text}")

    data = resp.json()

    # Extract text from Responses API structure
    outputs = data.get("output", [])
    if not outputs:
        return ""

    content_items = outputs[0].get("content", [])
    text_chunks = []
    for item in content_items:
        if item.get("type") == "output_text":
            if "text" in item:
                text_chunks.append(item["text"])
            elif isinstance(item.get("output_text"), dict) and "text" in item["output_text"]:
                text_chunks.append(item["output_text"]["text"])

    return "".join(text_chunks)


@app.post("/ask", response_model=PromptResponse)
def ask(req: PromptRequest):
    try:
        reply = call_openai(req.prompt)
        return PromptResponse(reply=reply)
    except RuntimeError as e:
        # Internal error, but return a clean JSON message
        raise HTTPException(status_code=500, detail=str(e))