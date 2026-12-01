'''
18. IT 기업 표준 사내 문서 PDF 4종 자동 생성 및 텍스트 추출
2. WSL2 환경 한글 PDF 4종 생성 & pypdf 추출 검증 
'''

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from pypdf import PdfReader
PDF_DIR = Path("company_pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("Malgun", "/mnt/c/Windows/Fonts/malgun.ttf"))
DOCS = [
    ("01_IT_보안_및_접근제어_규정.pdf", "DMDG Tech IT 보안 규정", [
        (
            "제2조 (API 키 및 퇴사자 관리)",
            "모든 API 키는 Git에 커밋할 수 없으며 .env에 보관합니다. "
            "퇴사자 발생 시 1시간 이내에 VPN, GitHub, AWS IAM 계정을 회수합니다.",
        ),
        (
            "제3조 (외부 AI 업로드 금지)",
            "기밀 문서는 외부 퍼블릭 AI에 업로드할 수 없으며 "
            "사내 로컬 EXAONE 1.2B 에이전트만 사용해야 합니다.",
        ),
    ]),
    ("02_백엔드_API_개발_및_배포_표준가이드.pdf", "백엔드 API 배포 표준 가이드", [
        (
            "1. Git-Flow 및 코드 리뷰",
            "main 브랜치 직접 푸시는 금지하며 "
            "feature/티켓번호 브랜치에서 개발 후 PR 승인을 거쳐 병합합니다.",
        ),
        ("2. 배포 체크리스트", "pytest 100% 통과, .env 누락 확인, /health 200ms 이하 응답을 필수로 검증합니다."),
    ]),
    ("03_인프라_장애_대응_런북_매뉴얼.pdf", "인프라 및 AI 서버 장애 대응 런북", [
        (
            "장애 1: VRAM OOM",
            "Modelfile의 num_ctx를 2048로 하향하고 "
            "OLLAMA_KV_CACHE_TYPE=q8_0 설정 후 ollama를 재시작합니다.",
        ),
        (
            "장애 2: systemd 서비스 무응답",
            "journalctl -u exaone-agent -n 50 --no-pager 로 "
            "에러 확인 후 sudo systemctl restart exaone-agent 를 실행합니다.",
        ),
    ]),
    ("04_신규_입사자_온보딩_및_사내_복지_안내서.pdf", "신규 입사자 온보딩 및 복지 안내서", [
        (
            "1. 근무 및 연차 제도",
            "코어 타임(10:30~16:00) 기반 자율 출퇴근제를 운영하며 "
            "반반차(2시간) 연차를 자유롭게 사용합니다.",
        ),
        ("2. 교육 및 GPU 지원", "기술 도서 및 강의는 월 20만원 한도 내 실비 지원하며 AI 테스트 GPU를 즉시 할당합니다."),
    ]),
]
styles = getSampleStyleSheet()
t_style = ParagraphStyle(
    "KT", parent=styles["Heading1"], fontName="Malgun", fontSize=15, spaceAfter=12
)
h_style = ParagraphStyle(
    "KH", parent=styles["Heading2"], fontName="Malgun",
    fontSize=11, spaceBefore=8, spaceAfter=4,
)
b_style = ParagraphStyle(
    "KB", parent=styles["Normal"], fontName="Malgun", fontSize=10, leading=15
)
for fname, title, secs in DOCS:
    out = PDF_DIR / fname
    doc = SimpleDocTemplate(str(out), pagesize=A4)
    story = [Paragraph(title, t_style), Spacer(1, 4)]
    for h, b in secs:
        story += [Paragraph(h, h_style), Paragraph(b, b_style)]
    doc.build(story)
    text = "\n".join(p.extract_text() or "" for p in PdfReader(str(out)).pages)
    print(f"[PASS] {fname} 생성 & 추출 확인 ({len(text)} chars)")
