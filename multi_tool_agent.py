'''
07. 웹 검색(DuckDuckGo)과 로컬 텍스트 파일 읽기 도구 확장
1. 파일 읽기 + 웹 검색 통합 도구 


'''


from pathlib import Path
from duckduckgo_search import DDGS
def read_local_file(filename: str) -> str:
    p = Path(filename)
    if p.exists():
        return p.read_text(encoding="utf-8")[:400]
    return f"파일이 없습니다: {filename}"
def web_search(query: str) -> str:
    with DDGS() as ddgs:
        items = list(ddgs.text(query, max_results=2))
    return "\n".join([f"- {x.get('title')}: {x.get('body', '')[:100]}" for x in items])
if __name__ == "__main__":
    print("[Modelfile 읽기]\n", read_local_file("Modelfile"))
    print("\n[웹 검색 테스트]\n", web_search("LG EXAONE 1.2B"))
