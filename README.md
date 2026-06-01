# Agentic AI Research Agent

매일 YouTube 채널과 arXiv에서 Agentic AI 관련 최신 연구를 자동 수집·분석하여 상위 3건을 일일 리포트로 정리하는 Claude Code 에이전트 시스템.

## 구조

```
research-agent/
├── CLAUDE.md                          # 메인 오케스트레이터
├── .claude/
│   ├── agents/
│   │   ├── collector-youtube/         # YouTube 수집 서브에이전트
│   │   └── collector-arxiv/           # arXiv 수집 서브에이전트
│   └── skills/
│       ├── fetch-youtube/             # YouTube API + transcript 스크립트
│       ├── fetch-arxiv/               # arXiv 검색 스크립트
│       └── report-generator/          # 병합 + MD 리포트 생성 스크립트
├── config/sources.json                # 수집 소스 설정
└── output/                            # 생성된 일일 리포트
```

## 시작하기

**1. 의존성 설치**
```bash
pip install -r requirements.txt
```

**2. API 키 설정**
```bash
cp .env.example .env
# .env에 YOUTUBE_API_KEY 입력
```

**3. 수집 소스 설정**

`config/sources.json`에서 YouTube 채널 ID와 arXiv 검색 쿼리를 수정한다.

**4. 실행**
```bash
claude --print "오늘 날짜로 CLAUDE.md 워크플로우를 실행해서 Agentic AI 일일 리포트를 생성해줘."
```

## 출력 예시

`output/YYYY-MM-DD_daily_report.md` 형태로 생성되며, 아래 6개 컬럼의 테이블을 포함한다.

| 제목 / 출처 | 핵심 기여 | 핵심 방법론 | 성능 수치 | 적용 가능성 | 중요도 |
|---|---|---|---|---|---|
| 논문명 (링크) | ... | ... | ... | ... | 상/중/하 — 근거 |

## 워크플로우

```
소스 설정 로드 → 병렬 수집 (YouTube + arXiv) → 병합·중복 제거
→ 상세 분석 (6개 컬럼) → 상위 3개 선별 → MD 리포트 생성
```

- YouTube는 1차 관련성 필터 통과 항목만 transcript 분석 (API 비용 최적화)
- 수집 실패 시 해당 소스 스킵 후 계속 진행
- 후보 3건 미만이면 에스컬레이션
