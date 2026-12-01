'''
11. 관리자용 SQLite 세션 목록 및 대화 조회(GET) API
저장된 모든 세션 목록과 대화 건수를 한눈에 확인하는 관리자 조회( GET) API 서버( server-adm1n.py)S
구축합니다

1. 관리자 조회 API 서버
'''

import sqlite3
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
app = FastAPI(title="EXAONE Admin Query API")
DB = "exaone_sessions.db"
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
@app.get("/api/admin/sessions")
async def list_sessions():
    with sqlite3.connect(DB) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            "SELECT session_id, COUNT(*) AS message_count, "
            "MAX(created_at) AS last_active_at "
            "FROM chat_history GROUP BY session_id"
        ).fetchall()
    return {"sessions": [dict(r) for r in rows]}
