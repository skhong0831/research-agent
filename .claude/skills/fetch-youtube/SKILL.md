# fetch-youtube

## 역할
YouTube Data API v3로 채널별 영상 목록을 조회하고,
youtube-transcript-api로 자막(transcript)을 추출하는 스크립트 도구 모음.

## 사전 조건
- 환경변수 `YOUTUBE_API_KEY` 설정 필요 (`.env` 또는 shell export)
- Python 의존성: `google-api-python-client`, `youtube-transcript-api`

---

## 스크립트

### get_channel_videos.py
채널 ID와 날짜를 받아 해당 날짜(24h)의 영상 목록을 조회한다.

```bash
python .claude/skills/fetch-youtube/scripts/get_channel_videos.py \
  --channel CHANNEL_ID \
  --date YYYY-MM-DD
```

**출력 (stdout, JSON 배열):**
```json
[
  {
    "id": "VIDEO_ID",
    "title": "영상 제목",
    "description": "설명",
    "published_at": "2026-06-01T10:00:00Z",
    "channel_title": "채널명"
  }
]
```

---

### get_transcript.py
영상 ID를 받아 transcript(자막) 전문을 반환한다.
영어 자막 우선, 없으면 자동 생성 자막 사용.

```bash
python .claude/skills/fetch-youtube/scripts/get_transcript.py \
  --video_id VIDEO_ID
```

**출력 (stdout, JSON):**
- 성공: `{"transcript": "전체 텍스트", "status": "success"}`
- 실패: exit code 1 반환 (자막 없음 / API 오류)
