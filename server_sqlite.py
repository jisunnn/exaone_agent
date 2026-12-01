'''
10. LangGraph 세션 대화 기록의 SQLite 영구 저장
메모리( dict)0il 지장된 대화는 서버가 재시작되면 사라집니다. sq1ite3 데이터베이스(
대화를 영구 지장하 서버를 껐다 켜도 기억이 유지되도록 업그레이드합니다.

1. SQLite 영구 저장 서버 ( server-sqlite•py)


'''


import ollama
import sqlite3
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
app = FastAPI(title="EXAONE SQLite Persistence API")
DB = "exaone_sessions.db"
with sqlite3.connect(DB) as c:
    c.execute(
        "CREATE TABLE IF NOT EXISTS chat_history ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "session_id TEXT, role TEXT, content TEXT, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
class ChatReq(BaseModel):
    session_id: str = "sess_01"
    message: str
@app.post("/api/chat")
async def chat(req: ChatReq):
    with sqlite3.connect(DB) as c:
        rows = c.execute(
            "SELECT role, content FROM chat_history "
            "WHERE session_id = ? ORDER BY id ASC",
            (req.session_id,),
        ).fetchall()
        msgs = [{"role": r[0], "content": r[1]} for r in rows]
        msgs.append({"role": "user", "content": req.message})
        opts = {"temperature": 0.6, "num_ctx": 4096}
        try:
            res = ollama.chat(model="exaone-1.2b-3gb", messages=msgs, options=opts)
        except Exception as e:
            if "CUDA error" in str(e) or "500" in str(e):
                opts["num_gpu"] = 0
                res = ollama.chat(model="exaone-1.2b-3gb", messages=msgs, options=opts)
            else:
                raise
        reply = res["message"]["content"]
        sql_ins = "INSERT INTO chat_history (session_id, role, content) VALUES (?, ?, ?)"
        c.execute(sql_ins, (req.session_id, "user", req.message))
        c.execute(sql_ins, (req.session_id, "assistant", reply))
        c.commit()
    return {"session_id": req.session_id, "reply": reply}
@app.get("/api/history/{session_id}")
async def get_history(session_id: str):
    with sqlite3.connect(DB) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            "SELECT id, role, content, created_at FROM chat_history "
            "WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        ).fetchall()
    return {
        "session_id": session_id,
        "count": len(rows),
        "messages": [dict(r) for r in rows],
    }
