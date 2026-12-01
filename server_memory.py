'''
09. 세션 기반 대화 기4(Memory) 유지 및 문맥 연결

여러 사용자가 동시에 접속하거나 같은 사용자가 이전 대화를 이이랄 수 있도록 5”sl예-ld 기반 대화 메모리
( server-memory.py)를 구현합니다. 토큰의 효율적인 사용을 위해서 필요

1. 세션 메모리 서버



'''

import ollama
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
app = FastAPI(title="EXAONE Session Memory API")
SESSION_STORE: dict[str, list[dict]] = {}
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
class ChatReq(BaseModel):
    session_id: str = "default"
    message: str
@app.post("/chat")
async def chat(req: ChatReq):
    hist = SESSION_STORE.setdefault(req.session_id, [])
    hist.append({"role": "user", "content": req.message})
    opts = {"temperature": 0.6, "num_ctx": 4096}
    try:
        res = ollama.chat(model="exaone-1.2b-3gb", messages=hist, options=opts)
    except Exception as e:
        if "CUDA error" in str(e) or "500" in str(e):
            opts["num_gpu"] = 0
            res = ollama.chat(model="exaone-1.2b-3gb", messages=hist, options=opts)
        else:
            raise
    reply = res["message"]["content"]
    hist.append({"role": "assistant", "content": reply})
    return {"session_id": req.session_id, "reply": reply, "history_len": len(hist)}
