'''
12. 특정 세션 SQLite 대화 삭제(DELETE) API 및 관리자 대시보드 연동

2. 전제 통합 CRUD 서버 및 관리자 대시보드
'''


import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

# [기존 코드 유지] DB 초기화 및 FastAPI 앱 생성
DB_PATH = Path("exaone_sessions.db")
app = FastAPI(title="EXAONE 1.2B Admin CRUD")

with sqlite3.connect(DB_PATH) as conn:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS chat_history ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "session_id TEXT, role TEXT, content TEXT, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/admin")
class ChatReq(BaseModel):
    session_id: str = "sess_01"
    message: str

# [기존 코드 유지] 테스트용 대화 저장 API
@app.post("/api/chat")
async def chat(req: ChatReq):
    reply = f"[SQLite 저장] {req.message}"
    with sqlite3.connect(DB_PATH) as conn:
        sql_ins = (
            "INSERT INTO chat_history (session_id, role, content) "
            "VALUES (?, ?, ?)"
        )
        conn.execute(sql_ins, (req.session_id, "user", req.message))
        conn.execute(sql_ins, (req.session_id, "assistant", reply))
        conn.commit()
    return {"session_id": req.session_id, "reply": reply}

# [기존 코드 유지] 관리자 세션 목록 조회(GET) API
@app.get("/api/admin/sessions")
async def list_sessions():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT session_id, COUNT(*) AS message_count, "
            "MAX(created_at) AS last_active_at "
            "FROM chat_history GROUP BY session_id "
            "ORDER BY last_active_at DESC"
        ).fetchall()
    return {"sessions": [dict(r) for r in rows]}

# ==========================================================
#  [신규 추가] 특정 세션 SQLite 대화 기록 삭제(DELETE) API
# ==========================================================
@app.delete("/api/admin/sessions/{session_id}")
async def delete_session(session_id: str):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "DELETE FROM chat_history WHERE session_id = ?",
            (session_id,),
        )
        conn.commit()
        deleted_rows = cur.rowcount
    if deleted_rows == 0:
        raise HTTPException(status_code=404, detail="삭제할 세션 기록이 존재하지 않습니다.")
    return {
        "status": "deleted",
        "session_id": session_id,
        "deleted_messages": deleted_rows,
    }
# ✨ [신규 추가 끝] ==========================================

# [기존 코드 유지] 관리자 대시보드 HTML (+ 신규 삭제 버튼/함수 포함)
@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard():
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>EXAONE 관리자 대시보드</title>
  <style>
    body { font-family: sans-serif; background: #0f172a; color: #f8fafc; margin: 2rem; }
    .card {
      background: #1e293b; padding: 1rem 1.25rem; border-radius: 10px;
      margin-bottom: 0.75rem; display: flex; justify-content: space-between;
      align-items: center; border: 1px solid #334155;
    }
    .btn-del {
      background: #ef4444; color: #fff; border: none; padding: 6px 14px;
      border-radius: 6px; cursor: pointer; font-weight: bold;
    }
  </style>
</head>
<body>
  <h1> EXAONE 1.2B 세션 관리 대시보드</h1>
  <div id="session-list">불러오는 중...</div>
  <script>
    async function loadSessions() {
      const res = await fetch('/api/admin/sessions');
      const data = await res.json();
      const box = document.getElementById('session-list');
      if (!data.sessions.length) { box.innerHTML = '<p>저장된 세션이 없습니다.</p>'; return; }
      box.innerHTML = data.sessions.map(s => `
        <div class="card" id="sess-${s.session_id}">
          <div>
            <strong>${s.session_id}</strong>
            (메시지 ${s.message_count}건 · ${s.last_active_at})
          </div>
          <!-- ✨ [신규 추가] 세션 삭제 버튼 -->
          <button class="btn-del"
                  onclick="deleteSession('${s.session_id}')"> 삭제</button>
          <!-- ✨ [신규 추가 끝] -->
        </div>
      `).join('');
    }

    // ✨ [신규 추가] DELETE API 호출 및 카드 즉시 제거 함수
    async function deleteSession(sessionId) {
      if (!confirm(`세션 [${sessionId}]의 모든 대화 기록을 삭제하시겠습니까?`)) return;
      const url = `/api/admin/sessions/${encodeURIComponent(sessionId)}`;
      const res = await fetch(url, { method: 'DELETE' });
      if (res.ok) { document.getElementById(`sess-${sessionId}`)?.remove(); }
      else { alert('삭제 실패'); }
    }
    
    // ✨ [신규 추가 끝]
    loadSessions();
  </script>
</body>
</html>'''
