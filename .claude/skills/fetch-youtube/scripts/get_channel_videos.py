#!/usr/bin/env python3
"""
YouTube 채널에서 지정된 날짜(24h)의 영상 목록을 조회한다.
YouTube Data API v3 사용. API 키는 환경변수 YOUTUBE_API_KEY에서 읽는다.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def get_channel_videos(channel_id: str, date: str) -> list[dict]:
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        print("Error: YOUTUBE_API_KEY 환경변수가 설정되지 않았습니다.", file=sys.stderr)
        sys.exit(1)

    target_date = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    published_after = target_date.isoformat()
    published_before = (target_date + timedelta(days=1)).isoformat()

    youtube = build("youtube", "v3", developerKey=api_key)

    try:
        response = (
            youtube.search()
            .list(
                part="snippet",
                channelId=channel_id,
                publishedAfter=published_after,
                publishedBefore=published_before,
                type="video",
                maxResults=50,
                order="date",
            )
            .execute()
        )
    except HttpError as e:
        print(f"Error: YouTube API 호출 실패 (채널 {channel_id}): {e}", file=sys.stderr)
        sys.exit(1)

    videos = []
    for item in response.get("items", []):
        snippet = item["snippet"]
        videos.append(
            {
                "id": item["id"]["videoId"],
                "title": snippet["title"],
                "description": snippet.get("description", ""),
                "published_at": snippet["publishedAt"],
                "channel_title": snippet["channelTitle"],
            }
        )

    return videos


def main():
    parser = argparse.ArgumentParser(description="YouTube 채널 영상 목록 조회")
    parser.add_argument("--channel", required=True, help="YouTube 채널 ID")
    parser.add_argument("--date", required=True, help="조회 날짜 (YYYY-MM-DD)")
    args = parser.parse_args()

    videos = get_channel_videos(args.channel, args.date)
    print(json.dumps(videos, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
