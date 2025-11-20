import os
import requests
import json

API_KEY = os.getenv("OPENAI_API_KEY")  # set this in your env
API_URL = "https://api.openai.com/v1/responses"

print("DEBUG API_KEY is set:", bool(API_KEY))

def call_openai(prompt: str) -> str:
    if not API_KEY:
        # Don't even try to call the API if the key isn't there
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "X-Client-Info": "MyGPTWrapper/0.1 Proof-of-Concept",
    }

    payload = {
        "model": "gpt-4.1-mini",
        "input": prompt,
        # optional but nice to be explicit:
        # "max_output_tokens": 256,
    }

    resp = requests.post(API_URL, headers=headers, json=payload)
    if resp.status_code != 200:
        # Helpful debug info
        raise RuntimeError(f"OpenAI error {resp.status_code}: {resp.text}")

    data = resp.json()

    # For simple text responses, text is usually here:
    # data["output"][0]["content"][0]["text"]
    # but we’ll be a bit defensive about structure. :contentReference[oaicite:0]{index=0}
    outputs = data.get("output", [])
    if not outputs:
        return ""

    content_items = outputs[0].get("content", [])
    text_chunks = []
    for item in content_items:
        if item.get("type") == "output_text":
            # Most common case: direct "text" field
            if "text" in item:
                text_chunks.append(item["text"])
            # Fallback in case it’s nested for some reason
            elif isinstance(item.get("output_text"), dict) and "text" in item["output_text"]:
                text_chunks.append(item["output_text"]["text"])

    return "".join(text_chunks)

if __name__ == "__main__":
    user_prompt = "Summarize what you can do in one sentence."
    reply = call_openai(user_prompt)
    print("Assistant:", reply)