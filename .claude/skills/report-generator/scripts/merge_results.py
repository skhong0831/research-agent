#!/usr/bin/env python3
"""
YouTube와 arXiv 수집 결과 JSON을 병합하고 ID 기준 중복을 제거한다.
어느 한 파일이 없어도 존재하는 파일만으로 병합을 진행한다.
"""
import argparse
import json
import sys
from pathlib import Path


def merge_results(youtube_path: str, arxiv_path: str, output_path: str) -> int:
    results = []
    seen_ids: set[str] = set()

    for path in [youtube_path, arxiv_path]:
        if not Path(path).exists():
            print(f"Warning: {path} 없음, 스킵", file=sys.stderr)
            continue
        with open(path, encoding="utf-8") as f:
            items = json.load(f)
        for item in items:
            item_id = item.get("id", "")
            if item_id and item_id not in seen_ids:
                seen_ids.add(item_id)
                results.append(item)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    return len(results)


def main():
    parser = argparse.ArgumentParser(description="수집 결과 병합 및 중복 제거")
    parser.add_argument("--youtube", required=True)
    parser.add_argument("--arxiv", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    count = merge_results(args.youtube, args.arxiv, args.output)
    print(json.dumps({"merged_count": count, "output": args.output}, ensure_ascii=False))


if __name__ == "__main__":
    main()
