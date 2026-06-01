# fetch-arxiv

## 역할
arXiv Python 패키지를 사용해 키워드로 최신 논문을 검색하고
메타데이터(제목, abstract, 저자, URL)를 추출하는 스크립트 도구.

## 사전 조건
- Python 의존성: `arxiv`
- 별도 API 키 불필요 (arXiv는 공개 API)

---

## 스크립트

### search_papers.py
검색 쿼리와 날짜를 받아 해당 날짜(24h) 제출 논문을 반환한다.

```bash
python .claude/skills/fetch-arxiv/scripts/search_papers.py \
  --query "agentic AI" \
  --date YYYY-MM-DD
```

**출력 (stdout, JSON 배열):**
```json
[
  {
    "id": "2406.12345",
    "title": "논문 제목",
    "abstract": "초록 전문",
    "authors": ["저자1", "저자2"],
    "published": "YYYY-MM-DD",
    "url": "https://arxiv.org/abs/2406.12345"
  }
]
```

- 결과 없음: 빈 배열 `[]`
- API 오류: stderr에 메시지 출력 후 exit code 1
