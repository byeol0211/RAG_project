"""✏️ 내 데이터 봇 설정 — 미니 프로젝트에서는 **이 파일 하나만** 고칩니다

   이 봇(bot_graph.py · slack_agent_bot.py)은 «무엇을 찾아 답하는 봇인가» 를 전부 여기서 읽습니다.
   기본값은 학칙 봇(10주차 학칙.pdf 전체)입니다. 내 데이터 봇으로 바꾸는 순서:

     ① 내 문서를  my_data/  폴더에 넣는다             (PDF · MD · TXT · CSV — 10주차 2교시 «형식»)
     ② python build_my_index.py                      → index_my/ 가 생긴다 (임베딩 · 저장)
     ③ 아래 «✏️» 표시 값을 내 주제로 바꾼다            (INDEX · TOPIC · 예시 질문 · 문서 이름 …)
     ④ python bot_graph.py                           → 터미널에서 먼저 확인
     ⑤ python slack_agent_bot.py                     → 슬랙에서

   ★ 10 · 12주차에 이미 만든 인덱스가 있으면 ① ② 를 건너뛰고 INDEX 에 그 폴더 경로만 적어도 됩니다.
     단, 그 인덱스를 만든 임베딩 모델과 .env 의 EMBED_MODEL 이 같아야 합니다 (다르면 차원이 달라 검색이 깨집니다).

  ⚠️ 아래 글자 안에 중괄호 { } 를 쓰지 마세요 — 프롬프트 틀(ChatPromptTemplate)이 변수로 읽습니다.
"""

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ── ✏️ ① 인덱스 — 어느 폴더의 벡터 인덱스를 읽나 (이 폴더 기준 경로) ─────────────
#    학칙 봇: "index_pdf"  (10주차 slack_bot_mode 에서 복사해 온 것)
#    내 데이터: "index_my"  (build_my_index.py 가 만든 것)  ·  12주차 인덱스: "../../../12week_new/code/…"
INDEX = os.getenv("BOT_INDEX", "index_workguide")
INDEX_DIR = (HERE / INDEX).resolve()

# ── ✏️ ② 무엇을 하는 봇인가 ──────────────────────────────────────────────
USE_RAG = True   # 문서에서 찾아 답하는 갈래 (② Agentic RAG)  — MCP 만 하는 팀은 False
USE_MCP = True   # 메모 도구 갈래 (③ MCP 도구 + 승인)          — RAG 만 하는 팀은 False (또는 --no-mcp)

BOT_INTRO = "WorkGuide AI 협업 도구 안내 봇"
TOPIC = "협업 도구"
TOPIC_DESC = "Git, GitHub, GitLab, Slack의 공식 문서와 기술 가이드에서 사용법을 찾아야 답할 수 있는 질문"
TOPIC_EXAMPLES = [
    "Git에서 브랜치를 생성하는 방법은?",
    "GitHub PR은 어떻게 만들어?",
    "GitLab의 Merge Request란 무엇인가?",
    "Slack에서 스레드는 어떻게 사용해?",
]
DOC_NAME = "Git, GitHub, GitLab, Slack 공식 가이드"
REWRITE_HINT = "Git · GitHub · GitLab · Slack 기능명과 작업명"
REWRITE_EXAMPLE = "'그거 어떻게 써?' → 'Git 브랜치를 생성하고 이동하는 방법은 무엇인가요?'"
CITE_EXAMPLE = "GitHub 문서 파일명 또는 PDF 쪽"
TOPIC_HELP = "Git · GitHub · GitLab · Slack의 사용법을 공식 자료에서 찾아 출처와 함께 답합니다"

# 터미널 데모 질문 — (스레드, 질문). 같은 스레드에서 이어 묻는 줄을 꼭 넣으세요 (① 기억 확인)
DEMO = [
    ("thread-A", "Git에서 브랜치를 생성하는 방법은?"),
    ("thread-A", "그럼 그 브랜치로 어떻게 이동해?"),
    ("thread-B", "깃허브 PR은 어떻게 만들어?"),
    ("thread-C", "GitLab의 Merge Request란 무엇인가?"),
    ("thread-D", "Slack에서 스레드는 어떻게 사용해?"),
    ("thread-E", "GitHub 공식 가이드 링크 알려줘."),
    ("thread-F", "동양미래대학교의 학사일정을 알려줘."),
]


# ── 출처 한 줄 — 슬랙 답 아래 «📚 근거» 에 쓰인다 (10주차 metadata 의 회수) ───────────
def source_label(doc) -> str:
    """metadata 로 «어디서 왔나» 한 줄을 만든다.

    학칙 인덱스(10주차 build_index.py): article «제29조(제적)» · page
    내 데이터 인덱스(build_my_index.py): title(문서 제목 · CSV 첫 칸) · page(PDF 쪽) · row(CSV 행)
    """
    m = doc.metadata
    head = m.get("title") or m.get("chapter") or m.get("heading") or ""
    service = m.get("service")
    where = m.get("relative_path") or m.get("source", "?")
    if m.get("page") is not None:
        where += f" p.{m['page']}"
    if m.get("row") is not None:
        where += f" 행{m['row']}"
    parts = [p for p in (service, head, where) if p]
    return " · ".join(parts)


# ─────────────────────────────────────────────────────────────────────────
# ✏️ 예시 — 내 데이터 봇으로 바꾼 모습 (주석을 풀고 위 값 대신 쓰세요)
#
# INDEX = os.getenv("BOT_INDEX", "index_my")
# INDEX_DIR = (HERE / INDEX).resolve()
# BOT_INTRO = "동아리 안내 봇"
# TOPIC = "동아리"
# TOPIC_DESC = "우리 동아리의 회칙 · 모임 일정 · 회비 · 장비 대여 규칙을 찾아봐야 답할 수 있는 질문"
# TOPIC_EXAMPLES = ["회비 얼마야?", "카메라 빌리려면 어떻게 해?", "정기 모임 언제야?"]
# DOC_NAME = "동아리 자료"
# REWRITE_HINT = "회칙 용어(회비·정기모임·장비대여·가입·탈퇴 등)"
# REWRITE_EXAMPLE = "'돈 언제 내?' → '회비 납부 기한은 언제인가요?'"
# CITE_EXAMPLE = "회칙.md"
# TOPIC_HELP = "회칙 · 일정 · 회비 · 장비 대여를 물으면 동아리 자료에서 찾아 출처와 함께 답합니다"
# DEMO = [("thread-A", "회비는 얼마예요?"), ("thread-A", "그럼 그거 언제까지 내요?"), ("thread-B", "안녕!")]
