# Agentic AI 연구 동향 수집·요약 에이전트 설계서

---

## 1. 작업 컨텍스트 문서

### 배경 및 목적

Agentic AI 분야는 매일 수십 편의 논문과 영상이 게시될 만큼 빠르게 발전하고 있다. 중요한 연구 혁신을 놓치지 않으면서도 방대한 콘텐츠를 일일이 확인하는 부담을 줄이기 위해, 자동 수집·분석·정리 에이전트 시스템을 구축한다.

### 범위

- **수집 대상**: YouTube 채널 (transcript 분석 포함), arXiv 등 연구 archive 사이트
- **주제 범위**: Agentic AI 전반 — multi-agent, tool use, planning, reasoning, memory, workflow orchestration 등
- **제외**: Agentic AI와 관련성이 낮은 AI 일반 주제 (이미지 생성, 음성 합성 등)
- **시간 범위**: 수집 실행 기준 최근 24시간 이내 게시된 콘텐츠

### 입출력 정의

| 구분 | 내용 |
|---|---|
| 입력 | `/config/sources.json` — YouTube 채널 목록, arXiv 검색 쿼리 설정 |
| 출력 | `/output/YYYY-MM-DD_daily_report.md` — 상위 3개 연구 분석 테이블 |
| 실행 주기 | 매일 1회 자동 실행 |
| 파일 정책 | 매일 새 파일 생성 (누적 덮어쓰기 없음) |

### 출력 테이블 컬럼 정의

| 컬럼 | 설명 | 비고 |
|---|---|---|
| 제목 / 출처 | 논문명 또는 영상 제목 + arXiv ID / YouTube URL | 필수 |
| 핵심 기여 | 기존 방법 대비 새로운 점 (1–2문장) | 필수 |
| 핵심 방법론 | 사용된 구조 / 알고리즘 / 핵심 아이디어 | 필수 |
| 성능 수치 | 벤치마크 결과, baseline 대비 개선폭 | 없으면 N/A |
| 적용 가능성 | 실제 시스템에 적용 가능한 시나리오 및 실용적 시사점 | 필수 |
| 중요도 | 상 / 중 / 하 + 판단 근거 1문장 | 필수 |

### 중요도 판단 루브릭

| 등급 | 기준 |
|---|---|
| 상 | 신규 패러다임 제시, 기존 SOTA 대비 큰 폭 성능 향상, 업계 전반에 영향 가능성 |
| 중 | 기존 방법의 유의미한 개선, 새로운 적용 영역 개척 |
| 하 | 점진적 개선, 기존 연구 재현·확인 수준 |

### 제약 조건

- transcript 분석은 1차 관련성 필터 통과 후에만 수행 (API 비용 및 처리 시간 최적화)
- 로컬 실행 환경 기준 설계 (외부 서버 배포 고려 없음)
- 동일 날짜 내 중복 항목 제거 필수 (제목 또는 URL 기준)

### 용어 정의

| 용어 | 정의 |
|---|---|
| 수집 원본 | API로 가져온 가공 전 원시 데이터 |
| 후보 | 1차 관련성 필터를 통과한 항목 |
| 리포트 | 최종 상위 3개 분석 결과를 담은 MD 파일 |
| transcript 폴백 | transcript 추출 실패 시 제목+설명만으로 분석하는 대체 처리 |

---

## 2. 워크플로우 정의

### 2.1 전체 흐름

```
[START] 스케줄 트리거 (매일 1회)
    │
    ▼
[STEP 1] 소스 설정 로드
    └── /config/sources.json 파싱 → 채널 목록, arXiv 쿼리 추출
    │
    ▼
[STEP 2] 병렬 수집 (서브에이전트 2개 동시 실행)
    ├── [2a] collector-youtube
    │       ├── 채널별 최근 24h 영상 목록 조회 (스크립트)
    │       ├── 제목+설명 기반 1차 관련성 필터 (LLM)
    │       └── 통과 항목만 transcript 추출 (스크립트)
    │           └── 실패 시 → 메타데이터 폴백 + 로그
    │
    └── [2b] collector-arxiv
            ├── 키워드 검색: 최근 24h 논문 목록 조회 (스크립트)
            └── abstract 기반 1차 관련성 필터 (LLM)
    │
    ▼
[STEP 3] 통합 및 중복 제거 (스크립트)
    ├── youtube_YYYYMMDD.json + arxiv_YYYYMMDD.json 병합
    └── 제목/URL 기준 중복 제거 → merged_YYYYMMDD.json
    │
    ▼
[STEP 4] 후보 수 검증
    ├── 후보 3개 이상 → STEP 5 진행
    └── 후보 3개 미만 → 에스컬레이션 (사용자 확인 요청 + 실행 중단)
    │
    ▼
[STEP 5] 상세 분석 (LLM — 메인 에이전트)
    ├── 후보 항목별 6개 컬럼 추출
    └── 중요도 판단 (루브릭 적용)
    │
    ▼
[STEP 6] 상위 3개 선별 (LLM — 메인 에이전트)
    ├── 중요도 기준 1차 순위 결정
    ├── 주제 다양성 고려 (같은 세부 주제 중복 지양)
    └── 선별 근거 기록
    │
    ▼
[STEP 7] 리포트 생성 (스크립트)
    ├── MD 파일 생성: /output/YYYY-MM-DD_daily_report.md
    └── 헤더(수집 통계) + 분석 테이블 + 푸터(실행 로그)
    │
    ▼
[END]
```

### 2.2 LLM 판단 영역 vs 스크립트 처리 영역

| 에이전트(LLM)가 수행 | 스크립트가 수행 |
|---|---|
| 1차 관련성 판단 (Agentic AI 여부) | YouTube API 호출 (영상 목록) |
| 6개 컬럼 추출 (핵심 기여, 방법론 등) | transcript 추출 |
| 중요도 판단 (루브릭 기반) | arXiv API 호출 |
| 상위 3개 선별 (중요도 + 다양성) | JSON 병합 및 중복 제거 |
| transcript 폴백 적용 여부 판단 | MD 파일 생성 (템플릿 포맷팅) |

### 2.3 단계별 성공 기준 및 실패 처리

| 단계 | 성공 기준 | 검증 방법 | 실패 처리 |
|---|---|---|---|
| STEP 1 | sources.json 파싱 성공, 소스 1개 이상 존재 | 스키마 검증 | **에스컬레이션** — 설정 오류이므로 자동 복구 불가 |
| STEP 2a (YouTube) | youtube_YYYYMMDD.json 생성 | 파일 존재 확인 | **스킵 + 로그** — arXiv 수집은 독립 진행 |
| STEP 2b (arXiv) | arxiv_YYYYMMDD.json 생성 | 파일 존재 확인 | **스킵 + 로그** — YouTube 수집은 독립 진행 |
| STEP 3 | merged_YYYYMMDD.json 생성 | 파일 존재 확인 | **자동 재시도 1회** → 실패 시 에스컬레이션 |
| STEP 4 | 후보 항목 3개 이상 | 항목 수 확인 | **에스컬레이션** — 리포트 생성 불가 상태 |
| STEP 5 | 모든 후보의 6개 컬럼 완성 | 스키마 검증 (필수 필드 존재) | **자동 재추출 최대 2회** → 이후 해당 항목 스킵 + 로그 |
| STEP 6 | 상위 3개 + 각각의 선별 근거 존재 | 스키마 검증 | **자동 재시도 1회** |
| STEP 7 | MD 파일 생성, 3개 항목 포함 확인 | 파일 존재 + 항목 수 | **자동 재시도 1회** → 실패 시 에스컬레이션 |

### 2.4 transcript 처리 분기 상세

```
영상 제목 + 설명
    │
    ▼
[LLM: Agentic AI 관련성?]
    ├── 관련 없음 → 스킵
    └── 관련 있음
            │
            ▼
        [스크립트: transcript 추출]
            ├── 성공 → transcript 전문을 분석 입력으로 전달
            └── 실패 (자막 없음 / API 오류)
                    │
                    └── [폴백] 제목 + 설명만으로 분석 진행
                            └── 출력 JSON에 content_type: "metadata_only" 표기
```

---

## 3. 구현 스펙

### 3.1 폴더 구조

```
/research-agent
  ├── CLAUDE.md                              # 메인 에이전트 지침 (오케스트레이터)
  ├── /.claude
  │   ├── /skills
  │   │   ├── /fetch-youtube
  │   │   │   ├── SKILL.md
  │   │   │   └── /scripts
  │   │   │       ├── get_channel_videos.py  # 채널별 최근 24h 영상 목록 조회
  │   │   │       └── get_transcript.py      # 영상 ID → transcript 추출
  │   │   ├── /fetch-arxiv
  │   │   │   ├── SKILL.md
  │   │   │   └── /scripts
  │   │   │       └── search_papers.py       # arXiv 키워드 검색 + 메타데이터 추출
  │   │   └── /report-generator
  │   │       ├── SKILL.md
  │   │       └── /scripts
  │   │           ├── merge_results.py       # JSON 병합 + 중복 제거
  │   │           └── create_report.py       # 분석 결과 JSON → MD 파일 생성
  │   └── /agents
  │       ├── /collector-youtube
  │       │   └── AGENT.md
  │       └── /collector-arxiv
  │           └── AGENT.md
  ├── /config
  │   └── sources.json                       # 수집 소스 설정 (런타임 입력)
  ├── /output
  │   ├── /raw                               # 중간 산출물 (서브에이전트 출력)
  │   │   ├── youtube_YYYYMMDD.json
  │   │   ├── arxiv_YYYYMMDD.json
  │   │   └── merged_YYYYMMDD.json
  │   └── YYYY-MM-DD_daily_report.md         # 최종 리포트
  └── /docs                                  # (선택) API 가이드, 참고 문서
```

### 3.2 CLAUDE.md 핵심 섹션 목록

- 역할 정의 (오케스트레이터, 분석 담당)
- 실행 트리거 및 워크플로우 단계 참조
- 서브에이전트 호출 방법 (collector-youtube, collector-arxiv 병렬 실행)
- 중요도 판단 루브릭
- 상위 3개 선별 기준 (중요도 우선 + 주제 다양성)
- 실패 처리 규칙 (재시도 횟수, 에스컬레이션 조건)
- 출력 파일 명명 규칙 (`YYYY-MM-DD_daily_report.md`)

### 3.3 에이전트 구조

| 에이전트 | 유형 | 역할 |
|---|---|---|
| CLAUDE.md (메인) | 오케스트레이터 | 전체 워크플로우 조율, STEP 5–7 직접 수행 |
| collector-youtube | 서브에이전트 | STEP 2a 전담: YouTube 수집 + 관련성 필터 + transcript 추출 |
| collector-arxiv | 서브에이전트 | STEP 2b 전담: arXiv 수집 + 관련성 필터 |

> **서브에이전트 분리 이유**: transcript 분석 시 컨텍스트가 급증하므로, 수집 단계를 격리해 메인 에이전트의 분석·선별 컨텍스트를 보호한다. 두 수집 에이전트는 병렬 실행 가능한 독립 작업이다.

### 3.4 서브에이전트 상세 명세

**collector-youtube**

| 항목 | 내용 |
|---|---|
| 트리거 | 메인 에이전트 STEP 2a 진입 시 호출 |
| 입력 | `{ channels: [...], date: "YYYY-MM-DD" }` — 프롬프트 인라인 |
| 출력 | `/output/raw/youtube_YYYYMMDD.json` |
| 참조 스킬 | fetch-youtube |
| AGENT.md 핵심 섹션 | 역할, 1차 관련성 판단 기준, transcript 폴백 처리, 출력 스키마 |

**collector-arxiv**

| 항목 | 내용 |
|---|---|
| 트리거 | 메인 에이전트 STEP 2b 진입 시 호출 |
| 입력 | `{ queries: [...], date: "YYYY-MM-DD" }` — 프롬프트 인라인 |
| 출력 | `/output/raw/arxiv_YYYYMMDD.json` |
| 참조 스킬 | fetch-arxiv |
| AGENT.md 핵심 섹션 | 역할, 1차 관련성 판단 기준, 출력 스키마 |

### 3.5 스킬 목록

| 스킬 | 역할 | 트리거 주체 | 주요 스크립트 |
|---|---|---|---|
| fetch-youtube | YouTube Data API로 영상 목록 조회 + transcript 추출 | collector-youtube | `get_channel_videos.py`, `get_transcript.py` |
| fetch-arxiv | arXiv API로 최신 논문 검색 및 메타데이터 추출 | collector-arxiv | `search_papers.py` |
| report-generator | 중간 JSON 병합·중복 제거 + MD 리포트 파일 생성 | 메인 에이전트 (STEP 3, 7) | `merge_results.py`, `create_report.py` |

### 3.6 산출물 파일 스키마

**중간 산출물: `youtube_YYYYMMDD.json` / `arxiv_YYYYMMDD.json`**

```json
[
  {
    "id": "문자열 (arXiv ID 또는 YouTube video ID)",
    "source_type": "youtube | arxiv",
    "title": "제목",
    "url": "원본 URL",
    "date": "YYYY-MM-DD",
    "content": "transcript 전문 또는 abstract 전문",
    "content_type": "transcript | abstract | metadata_only",
    "relevance": "high | medium",
    "relevance_reason": "관련성 판단 근거 1문장"
  }
]
```

**최종 리포트: `YYYY-MM-DD_daily_report.md` 구성**

```
# YYYY-MM-DD Agentic AI Daily Report

## 수집 통계
- 수집 소스: YouTube N개 채널, arXiv M개 쿼리
- 전체 후보: N건 (YouTube N건 + arXiv N건)
- 최종 선별: 3건

## 오늘의 주요 연구

| 제목 / 출처 | 핵심 기여 | 핵심 방법론 | 성능 수치 | 적용 가능성 | 중요도 |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | 상 — 근거 |

## 실행 로그
- 스킵 항목: N건 (사유)
- transcript 폴백 적용: N건
- 에러: 없음 / 있음 (내용)
```

### 3.7 외부 의존성 (구현 시 확인 필요)

| 도구 | 용도 | 비고 |
|---|---|---|
| YouTube Data API v3 | 채널 영상 목록 조회 | API 키 필요 |
| youtube-transcript-api (Python) | 자막 추출 | 자막 없는 영상 폴백 처리 필요 |
| arxiv (Python 패키지) | 논문 검색 | 무료 API |
| Claude API | LLM 판단 단계 | 프롬프트 캐싱 권장 (반복 시스템 프롬프트) |
