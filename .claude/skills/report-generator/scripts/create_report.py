#!/usr/bin/env python3
"""
선별된 3개 연구 분석 결과와 수집 통계로 MD 리포트 파일을 생성한다.
"""
import argparse
import json
import sys
from pathlib import Path

REPORT_TEMPLATE = """\
# {date} Agentic AI Daily Report

## 수집 통계
- 전체 후보: {total_count}건 (YouTube {youtube_count}건 + arXiv {arxiv_count}건)
- 최종 선별: 3건

## 오늘의 주요 연구

| 제목 / 출처 | 핵심 기여 | 핵심 방법론 | 성능 수치 | 적용 가능성 | 중요도 |
|---|---|---|---|---|---|
{table_rows}

## 실행 로그
{log_section}
"""


def build_table_row(item: dict) -> str:
    title_link = f"[{item['title']}]({item['url']})"
    importance_cell = f"**{item['importance']}** — {item.get('importance_reason', '')}"
    cells = [
        title_link,
        item.get("contribution", "N/A"),
        item.get("methodology", "N/A"),
        item.get("performance", "N/A"),
        item.get("applicability", "N/A"),
        importance_cell,
    ]
    return "| " + " | ".join(cells) + " |"


def compute_stats(merged_path: str) -> dict:
    if not Path(merged_path).exists():
        return {"total": 0, "youtube": 0, "arxiv": 0}
    with open(merged_path, encoding="utf-8") as f:
        items = json.load(f)
    youtube = sum(1 for i in items if i.get("source_type") == "youtube")
    arxiv = sum(1 for i in items if i.get("source_type") == "arxiv")
    return {"total": len(items), "youtube": youtube, "arxiv": arxiv}


def build_log_section(selected: list[dict]) -> str:
    lines = []
    metadata_only = [i for i in selected if i.get("content_type") == "metadata_only"]
    if metadata_only:
        titles = ", ".join(f'"{i["title"]}"' for i in metadata_only)
        lines.append(f"- Transcript 폴백 적용: {len(metadata_only)}건 ({titles})")
    else:
        lines.append("- Transcript 폴백: 없음")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="MD 리포트 파일 생성")
    parser.add_argument("--selected", required=True, help="선별된 3개 항목 JSON")
    parser.add_argument("--stats", required=True, help="병합 결과 JSON (통계용)")
    parser.add_argument("--output", required=True, help="출력 MD 파일 경로")
    parser.add_argument("--date", required=True, help="리포트 날짜 (YYYY-MM-DD)")
    args = parser.parse_args()

    with open(args.selected, encoding="utf-8") as f:
        selected = json.load(f)

    if len(selected) < 3:
        print(
            f"Error: 선별 항목이 3개 미만 ({len(selected)}건). 리포트 생성 불가.",
            file=sys.stderr,
        )
        sys.exit(1)

    stats = compute_stats(args.stats)
    table_rows = "\n".join(build_table_row(item) for item in selected[:3])
    log_section = build_log_section(selected[:3])

    report = REPORT_TEMPLATE.format(
        date=args.date,
        total_count=stats["total"],
        youtube_count=stats["youtube"],
        arxiv_count=stats["arxiv"],
        table_rows=table_rows,
        log_section=log_section,
    )

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(report)

    print(json.dumps({"status": "success", "output": args.output}, ensure_ascii=False))


if __name__ == "__main__":
    main()
