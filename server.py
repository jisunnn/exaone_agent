'''
08. FastAPI 실시간 웹 챗봇 HTML 인터페이스 구현

1. 월 첫봇 통합 서버

'''

import ollama
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
app = FastAPI(title="EXAONE Web Chatbot")
class Msg(BaseModel):
    text: str
@app.get("/", response_class=HTMLResponse)
async def home():
    return """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>EXAONE 1.2B 웹 챗봇</title>
</head>
<body style="font-family:sans-serif; max-width:720px; margin:2rem auto;">
  <h2>
🤖
 EXAONE 1.2B 로컬 웹 챗봇 (WSL2)</h2>
  <input id="q" style="width:75%; padding:8px;" placeholder="질문을 입력하세요"/>
  <button onclick="sendChat()" style="padding:8px 16px;">전송</button>
  <pre id="out" style="white-space:pre-wrap; margin-top:16px; padding:12px; background:#f8fafc; border:1px solid 
#cbd5e1; border-radius:6px;"></pre>
  <script>
  function sendChat() {
    document.getElementById('out').innerText = '
⏳
 생성 중...';
    fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: document.getElementById('q').value})
    }).then(r => r.json()).then(d => {
      document.getElementById('out').innerText = d.reply;
    });
  }
  </script>
</body>
</html>"""
@app.post("/chat")
async def chat(m: Msg):
    msgs = [{"role": "user", "content": m.text}]
    opts = {"temperature": 0.6, "num_ctx": 4096}
    try:
        res = ollama.chat(model="exaone-1.2b-3gb", messages=msgs, options=opts)
    except Exception as e:
        if "CUDA error" in str(e) or "500" in str(e):
            opts["num_gpu"] = 0
            res = ollama.chat(model="exaone-1.2b-3gb", messages=msgs, options=opts)
        else:
            raise
    return {"reply": res["message"]["content"]}
