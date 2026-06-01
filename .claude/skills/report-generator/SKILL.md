# report-generator

## 역할
수집 결과 JSON의 병합·중복 제거와
선별된 분석 결과를 MD 리포트 파일로 변환하는 스크립트 도구 모음.

---

## 스크립트

### merge_results.py
YouTube와 arXiv 수집 결과를 병합하고 ID 기준 중복을 제거한다.

```bash
python .claude/skills/report-generator/scripts/merge_results.py \
  --youtube output/raw/youtube_YYYYMMDD.json \
  --arxiv   output/raw/arxiv_YYYYMMDD.json \
  --output  output/raw/merged_YYYYMMDD.json
```

**출력 (stdout, JSON):**
```json
{"merged_count": 42, "output": "output/raw/merged_YYYYMMDD.json"}
```

- 어느 한 파일이 없어도 존재하는 파일만으로 병합 진행.

---

### create_report.py
선별된 3개 항목과 수집 통계로 MD 리포트 파일을 생성한다.

```bash
python .claude/skills/report-generator/scripts/create_report.py \
  --selected output/raw/selected_YYYYMMDD.json \
  --stats    output/raw/merged_YYYYMMDD.json \
  --output   output/YYYY-MM-DD_daily_report.md \
  --date     YYYY-MM-DD
```

**출력 (stdout, JSON):**
```json
{"status": "success", "output": "output/YYYY-MM-DD_daily_report.md"}
```

- `selected` 파일의 항목이 3개 미만이면 exit code 1.
