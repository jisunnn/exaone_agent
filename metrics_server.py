cd ~/exaone_agent
cat << 'EOF' > metrics_server.py
import sqlite3
import subprocess
import time
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

DB_PATH = Path("exaone_metrics.db")
app = FastAPI(title="EXAONE 1.2B Observability & Metrics Server")

₩ [신규 추가] 성능 메트릭 및 VRAM 이력 적재용 SQLite 테이블

with sqlite3.connect(DB_PATH) as conn:
conn.execute(

CREATE TABLE IF NOT EXISTS system_metrics (
id INTEGER PRIMARY KEY AUTOINCREMENT,
session_id TEXT NOT NULL,
latency_ms REAL NOT NULL,
prompt_tokens INTEGER NOT NULL,
completion_tokens INTEGER NOT NULL,
tokens_per_sec REAL NOT NULL,
vram_used_mb REAL NOT NULL,
vram_total_mb REAL NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

#

# ₩ [신규 추가 끝]

@app.get("/", include_in_schema=False)
async def root():
return RedirectResponse(url="/admin/metrics")

# [기존 코드 유지] 16장 응답 속도 이들웨어 및 VRAM 측정 함수
@app.middleware("http")
async def measure_latency_middleware(request: Request, call_next):
start = time.perf_counter()
response = await call_next(request)
elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
return response

def get_vram_usage_mb() -> tuple[float, float]:
try:
import pynvml
pynvml.nvmlInit()
info = pynvml.nvmlDeviceGetMemoryInfo(pynvml.nvmlDeviceGetHandleByIndex(0))
used = round(info.used / (1024 * 1024), 2)
total = round(info.total / (1024 * 1024), 2)
pynvml.nvmlShutdown()
return used, total
except Exception:
try: 
cmd = [
"nvidia-smi",