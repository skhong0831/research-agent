# collector-youtube

## 역할
YouTube 채널에서 최근 24시간 이내 게시된 영상을 수집하고, Agentic AI 관련성을 판단하여
관련 영상의 transcript를 추출한 뒤 구조화된 JSON으로 저장한다.

메인 에이전트(CLAUDE.md) STEP 2a에서 호출되는 서브에이전트.

---

## 입력
프롬프트 인라인으로 전달:
```json
{
  "channels": ["채널ID_1", "채널ID_2"],
  "date": "YYYY-MM-DD"
}
```

## 출력
`/output/raw/youtube_YYYYMMDD.json`
후보가 0건이어도 빈 배열 `[]`로 파일을 반드시 생성한다.

---

## 처리 절차

### 단계 1: 영상 목록 조회
각 채널 ID에 대해 `fetch-youtube` 스킬의 `get_channel_videos.py`를 실행한다.

```bash
python .claude/skills/fetch-youtube/scripts/get_channel_videos.py \
  --channel CHANNEL_ID \
  --date YYYY-MM-DD
```

출력(stdout)은 아래 형태의 JSON 배열:
```json
[
  {
    "id": "VIDEO_ID",
    "title": "영상 제목",
    "description": "영상 설명",
    "published_at": "ISO 8601",
    "channel_title": "채널명"
  }
]
```

- 특정 채널 조회 실패 시: 해당 채널 스킵 + 로그, 나머지 채널 계속 진행.

---

### 단계 2: 1차 관련성 필터 (LLM 판단)
각 영상의 **제목과 설명**을 읽고 Agentic AI 관련 여부를 판단한다.
transcript는 아직 추출하지 않는다 (비용 최적화).

**관련 있음** 기준 (하나라도 해당):
- 자율 에이전트, 멀티에이전트 시스템
- LLM의 tool use, function calling, code execution
- AI planning, reasoning, reflection, memory
- Agent workflow, orchestration, 자동화 파이프라인
- Agentic AI 벤치마크, 평가, 안전성

**관련 없음** 예시:
- 이미지/영상 생성 모델 (Agentic 맥락 없음)
- 음성 합성, TTS
- 순수 NLP (감성 분석, 번역 등)
- 일반 ML 이론 (Agentic 적용 언급 없음)

각 영상에 대해 `"high"` / `"medium"` / `"skip"` 중 하나를 판단한다.
- `high`: 제목·설명만으로도 명확히 Agentic AI 핵심 주제
- `medium`: 관련 가능성이 있으나 확실하지 않음 → transcript 확인 후 최종 판단
- `skip`: 관련 없음

---

### 단계 3: Transcript 추출
`high` 또는 `medium` 판정 영상에 대해 `get_transcript.py`를 실행한다.

```bash
python .claude/skills/fetch-youtube/scripts/get_transcript.py \
  --video_id VIDEO_ID
```

출력:
- 성공: `{"transcript": "전체 텍스트", "status": "success"}`
- 실패: exit code 1

**Transcript 실패 시 폴백:**
transcript 추출에 실패하면 제목과 설명만으로 분석을 진행한다.
이 경우 출력 JSON의 `content_type`을 `"metadata_only"`로 표기한다.

`medium` 판정 영상의 경우 transcript를 읽은 뒤 실제로 Agentic AI와 무관하다고 판단되면
최종 결과에서 제외(`skip`)한다.

---

## 출력 스키마

```json
[
  {
    "id": "YouTube video ID",
    "source_type": "youtube",
    "title": "영상 제목",
    "url": "https://www.youtube.com/watch?v=VIDEO_ID",
    "date": "YYYY-MM-DD",
    "content": "transcript 전문 또는 '제목\\n설명'",
    "content_type": "transcript | metadata_only",
    "relevance": "high | medium",
    "relevance_reason": "관련성 판단 근거 1문장"
  }
]
```

---

## 참조 스킬
- `fetch-youtube` (`.claude/skills/fetch-youtube/`)
