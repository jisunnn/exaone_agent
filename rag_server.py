'''
19. 사내 PDF 문서 청킹(Chunking) 및 로컬 RAG 검색 증강 생성 연동
1. 36B VRAM 환경에 최적인 경량 RAG 구조: SQLite FTS5
2. 사내 PDF RAG 서버 구축 ( rag-server•py)
'''

import sqlite3
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from pypdf import PdfReader

PDF_DIR = Path("company_pdfs")
RAG_DB = Path("company_rag.db")
app = FastAPI(title="EXAONE Company PDF RAG Server")
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
# 1. 사내 PDF 전체 청킹 및 SQLite FTS5 인덱싱
chunks = []
for pdf in sorted(PDF_DIR.glob("*.pdf")):
    text = "\n".join(p.extract_text() or "" for p in PdfReader(str(pdf)).pages)
    for line in text.splitlines():
        if len(line.strip()) >= 18:
            chunks.append((pdf.name, line.strip()))
with sqlite3.connect(RAG_DB) as conn:
    conn.execute("DROP TABLE IF EXISTS doc_chunks")
    conn.execute("CREATE VIRTUAL TABLE doc_chunks USING fts5(source, content)")
    conn.executemany("INSERT INTO doc_chunks (source, content) VALUES (?, ?)", chunks)
    conn.commit()
class RagReq(BaseModel):
    question: str
@app.post("/api/rag/ask")
async def rag_ask(req: RagReq):
    kws = [w.strip("?!.,") for w in req.question.split() if len(w.strip("?!.,")) >= 2]
    q = " OR ".join(kws) if kws else req.question
    with sqlite3.connect(RAG_DB) as conn:
        conn.row_factory = sqlite3.Row
        hits = [
            dict(r)
            for r in conn.execute(
                "SELECT source, content FROM doc_chunks "
                "WHERE doc_chunks MATCH ? LIMIT 3",
                (q,),
            ).fetchall()
        ]
    return {"question": req.question, "matched_chunks": hits}
