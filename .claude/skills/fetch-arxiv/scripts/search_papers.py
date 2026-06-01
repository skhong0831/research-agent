#!/usr/bin/env python3
"""
arXiv에서 지정된 날짜(24h) 제출 논문을 키워드로 검색한다.
arxiv Python 패키지 사용. API 키 불필요.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone

import arxiv


def search_papers(query: str, date: str) -> list[dict]:
    target_date = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    date_end = target_date + timedelta(days=1)

    client = arxiv.Client(num_retries=3, delay_seconds=3)
    search = arxiv.Search(
        query=query,
        max_results=100,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    papers = []
    try:
        for result in client.results(search):
            # arXiv API는 UTC 기준 날짜로 반환
            submitted = result.published
            if submitted.tzinfo is None:
                submitted = submitted.replace(tzinfo=timezone.utc)

            # target_date 이전이면 이후 결과는 더 이전이므로 중단
            if submitted < target_date:
                break
            # target_date+1일 이후는 스킵
            if submitted >= date_end:
                continue

            papers.append(
                {
                    "id": result.entry_id.split("/")[-1],
                    "title": result.title.strip(),
                    "abstract": result.summary.strip(),
                    "authors": [a.name for a in result.authors[:5]],
                    "published": result.published.strftime("%Y-%m-%d"),
                    "url": result.entry_id,
                }
            )
    except Exception as e:
        print(f"Error: arXiv API 호출 실패 (query: {query}): {e}", file=sys.stderr)
        sys.exit(1)

    return papers


def main():
    parser = argparse.ArgumentParser(description="arXiv 논문 검색")
    parser.add_argument("--query", required=True, help="검색 쿼리")
    parser.add_argument("--date", required=True, help="조회 날짜 (YYYY-MM-DD)")
    args = parser.parse_args()

    papers = search_papers(args.query, args.date)
    print(json.dumps(papers, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
