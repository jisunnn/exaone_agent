'''
05. FastAPI 백엔드 구축 • Swagger 기초 이해 및 LangGraph 연동
2. FastAPI 로컬 API 서버 구축 (mampy)

'''


from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import ollama

# 서버생성
app = FastAPI(
    title="EXAONE 1.2B Local API",
    description="WSL2 Ubuntu에서 100% GPU로 구동되는 로컬 AI 에이전트 API",
    version="1.0",
)

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
    
# swagger ui의 기본 형태를 만들어준다.
class ChatRequest(BaseModel):
    prompt: str
    system_prompt: str | None = None

@app.post(
    "/api/chat",
    summary="EXAONE 1.2B 단일 대화 요청",
    description="사용자 질문(prompt)을 받아 로컬 Ollama(exaone-1.2b-3gb)로 추론 결과를 반환합니다.",
)
async def chat_with_exaone(request: ChatRequest):
    try:
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})
        opts = {"temperature": 0.6, "num_ctx": 4096}
        try:
            response = ollama.chat(
                model="exaone-1.2b-3gb", messages=messages, options=opts
            )
        except Exception as gpu_err:
            if "CUDA error" in str(gpu_err) or "500" in str(gpu_err):
                opts["num_gpu"] = 0
                response = ollama.chat(
                    model="exaone-1.2b-3gb", messages=messages, options=opts
                )
            else:
                raise
        return {
            "status": "success",
            "model": "exaone-1.2b-3gb",
            "reply": response["message"]["content"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
