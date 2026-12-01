import os
import ollama
MODEL_NAME = os.getenv("LLM_MODEL", "exaone-1.2b-3gb")
print(f"[INFO] Active LLM_MODEL = {MODEL_NAME}")
res = ollama.chat(
    model=MODEL_NAME,
    messages=[{"role": "user", "content": "자기소개를 한 줄로 해줘."}],
    options={"temperature": 0.4, "num_ctx": 2048},
)
print(res["message"]["content"])
