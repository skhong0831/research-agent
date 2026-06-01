#!/usr/bin/env python3
"""
YouTube 영상 ID로 transcript(자막)를 추출한다.
영어 수동 자막 우선, 없으면 자동 생성 자막 사용.
youtube-transcript-api 사용.
"""
import argparse
import json
import sys

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled


def get_transcript(video_id: str) -> str | None:
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        try:
            transcript = transcript_list.find_manually_created_transcript(["en"])
        except NoTranscriptFound:
            transcript = transcript_list.find_generated_transcript(["en"])

        entries = transcript.fetch()
        return " ".join(entry["text"] for entry in entries)

    except TranscriptsDisabled:
        print(f"Warning: 자막 비활성화 ({video_id})", file=sys.stderr)
        return None
    except NoTranscriptFound:
        print(f"Warning: 영어 자막 없음 ({video_id})", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Warning: transcript 추출 실패 ({video_id}): {e}", file=sys.stderr)
        return None


def main():
    parser = argparse.ArgumentParser(description="YouTube 영상 transcript 추출")
    parser.add_argument("--video_id", required=True, help="YouTube 영상 ID")
    args = parser.parse_args()

    text = get_transcript(args.video_id)
    if text:
        print(json.dumps({"transcript": text, "status": "success"}, ensure_ascii=False))
    else:
        print(json.dumps({"transcript": None, "status": "failed"}, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
