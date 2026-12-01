'''
20. 사내 PDF에서 로컬 모텔 학습용 Q&A lnstruction 데이터셋( .」s에1) 자동
구축
1. RAG를 넘어 모텔 자제에 사내 지식 내재화하기 (lnstruction.jsonl
실시간 경색(RAG)뿐 아니라, 로컬 모일(E瀰ONE 1.2B / LoRA 어댑터) 자제에 우리 회사의 용어•절자•문체를
학습시기려면 PDF 원문들 instruction / input output JSONL 포맷으로 정제하아 합니다.

2. 학습 데이터섯 추출 스크맆트

'''


import json
from pathlib import Path
from pypdf import PdfReader

PDF_DIR = Path("company_pdfs")
OUT_JSONL = Path("company_train.jsonl")
records = []
for pdf in sorted(PDF_DIR.glob("*.pdf")):
    full_text = "\n".join(p.extract_text() or "" for p in PdfReader(str(pdf)).pages)
    lines = [ln.strip() for ln in full_text.splitlines() if ln.strip()]
    title = lines[0] if lines else pdf.stem
    records.append({
        "instruction": f"사내 문서 '{title}'의 핵심 규정과 실무 절차를 설명해 주세요.",
        "input": f"출처 파일: {pdf.name}",
        "output": "\n".join(lines[1:]),
    })
jsonl_body = "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n"
OUT_JSONL.write_text(jsonl_body, encoding="utf-8")
print(f"[PASS] 학습용 JSONL 생성 완료: {OUT_JSONL} ({len(records)}건)")
