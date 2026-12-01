'''
4• LangGraph 에이전트 연동
'''

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
# 1. 노드 함수 정의 (GPU 오류 시 CPU 안전 모드 자동 전환 내장)
def call_model(state: MessagesState):
    messages = [
        SystemMessage(content="당신은 저사양 환경에서 동작하는 효율적인 한국어 AI 어시스턴트입니다.")
    ] + state["messages"]
    try:
        llm = ChatOllama(model="exaone-1.2b-3gb", temperature=0.6, num_ctx=4096)
        response = llm.invoke(messages)
    except Exception as e:
        if "CUDA error" in str(e) or "500" in str(e):
            print("[알림] GPU 호환성 문제로 CPU 안전 모드(num_gpu=0)로 자동 전환합니다.")
            llm_cpu = ChatOllama(
                model="exaone-1.2b-3gb", temperature=0.6, num_ctx=4096, num_gpu=0
            )
            response = llm_cpu.invoke(messages)
        else:
            raise
    return {"messages": [response]}
# 2. LangGraph 워크플로우 구성 (START -> exaone_node -> END)
workflow = StateGraph(MessagesState)
workflow.add_node("exaone_node", call_model)
workflow.add_edge(START, "exaone_node")
workflow.add_edge("exaone_node", END)
app = workflow.compile()
if __name__ == "__main__":
    q = "안녕! 너는 어떤 모델이니? 핵심만 간단히 소개해줘."
    initial_state = {"messages": [HumanMessage(content=q)]}
    print("--- 에이전트 실행 중 ---")
    result = app.invoke(initial_state)
    for message in result["messages"]:
        print(f"[{message.type.upper()}] {message.content}")
