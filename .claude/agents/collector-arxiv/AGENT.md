# collector-arxiv

## 역할
arXiv에서 최근 24시간 이내 게시된 Agentic AI 관련 논문을 수집하고,
관련성을 필터링하여 구조화된 JSON으로 저장한다.

메인 에이전트(CLAUDE.md) STEP 2b에서 호출되는 서브에이전트.

---

## 입력
프롬프트 인라인으로 전달:
```json
{
  "queries": ["agentic AI", "multi-agent LLM", "..."],
  "date": "YYYY-MM-DD"
}
```

## 출력
`/output/raw/arxiv_YYYYMMDD.json`
후보가 0건이어도 빈 배열 `[]`로 파일을 반드시 생성한다.

---

## 처리 절차

### 단계 1: 논문 검색
각 쿼리에 대해 `fetch-arxiv` 스킬의 `search_papers.py`를 실행한다.

```bash
python .claude/skills/fetch-arxiv/scripts/search_papers.py \
  --query "QUERY_STRING" \
  --date YYYY-MM-DD
```

출력(stdout)은 아래 형태의 JSON 배열:
```json
[
  {
    "id": "arXiv ID",
    "title": "논문 제목",
    "abstract": "초록 전문",
    "authors": ["저자1", "저자2"],
    "published": "YYYY-MM-DD",
    "url": "https://arxiv.org/abs/..."
  }
]
```

- 특정 쿼리 실패 시: 해당 쿼리 스킵 + 로그, 나머지 쿼리 계속 진행.

---

### 단계 2: 중복 제거
여러 쿼리에서 동일한 arXiv ID가 나올 수 있다.
arXiv ID 기준으로 중복을 제거한다.

---

### 단계 3: 1차 관련성 필터 (LLM 판단)
각 논문의 **제목과 abstract**를 읽고 Agentic AI 관련 여부를 판단한다.

**관련 있음** 기준 (하나라도 해당):
- LLM 기반 자율 에이전트 설계, 아키텍처, 평가
- 멀티에이전트 협업, 통신, 역할 분담
- Tool use, function calling, code generation, action 실행
- 에이전트 planning, chain-of-thought, reflection, self-correction
- 에이전트 memory, long-context, knowledge retrieval
- Agentic AI 벤치마크, 안전성, alignment

**관련 없음** 예시:
- LLM pretraining, 아키텍처 개선 (Agentic 적용 언급 없음)
- 컴퓨터 비전, 음성 처리
- 강화학습 (Agentic 맥락 없는 순수 RL)
- 자연어 처리 일반 태스크

각 논문에 대해 `"high"` / `"medium"` / `"skip"` 중 하나를 판단한다.
- `high`: abstract만으로도 Agentic AI 핵심 기여가 명확
- `medium`: 관련 가능성이 있으나 확실하지 않음 → 포함하되 중요도 낮게 반영
- `skip`: 관련 없음

---

## 출력 스키마

```json
[
  {
    "id": "arXiv ID (예: 2406.12345)",
    "source_type": "arxiv",
    "title": "논문 제목",
    "url": "https://arxiv.org/abs/arXiv_ID",
    "date": "YYYY-MM-DD",
    "content": "abstract 전문",
    "content_type": "abstract",
    "relevance": "high | medium",
    "relevance_reason": "관련성 판단 근거 1문장"
  }
]
```

---

## 참조 스킬
- `fetch-arxiv` (`.claude/skills/fetch-arxiv/`)
