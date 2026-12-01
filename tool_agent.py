'''
06. LangGraph 에이전트에 파이썬 커스텀 도구 연동하기
1. 계산기•시각 도구 통합 LangGraph 에이전트

'''

from datetime import datetime
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
def multiply(a: int, b: int) -> int:
    return a * b
def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def tool_router_node(state: AgentState):
    q = str(state["messages"][-1].content)
    if "곱" in q or "*" in q:
        import re
        nums = [int(n) for n in re.findall(r"\d+", q)]
        if len(nums) >= 2:
            ans = f"[계산기 도구 실행] {nums[0]} × {nums[1]} = {multiply(nums[0], nums[1])}"
            return {"messages": [{"role": "assistant", "content": ans}]}
    if "시간" in q or "몇 시" in q:
        msg = f"[시각 도구 실행] 현재 시각은 {get_current_time()} 입니다."
        return {"messages": [{"role": "assistant", "content": msg}]}
    fallback = "[EXAONE 응답] 계산이나 시간 관련 질문을 입력해 보세요."
    return {"messages": [{"role": "assistant", "content": fallback}]}
builder = StateGraph(AgentState)
builder.add_node("tool_router", tool_router_node)
builder.add_edge(START, "tool_router")
builder.add_edge("tool_router", END)
graph = builder.compile()
if __name__ == "__main__":
    r1 = graph.invoke({"messages": [{"role": "user", "content": "123 곱하기 45는?"}]})
    print(r1["messages"][-1].content)
    r2 = graph.invoke({"messages": [{"role": "user", "content": "지금 몇 시야?"}]})
    print(r2["messages"][-1].content)
