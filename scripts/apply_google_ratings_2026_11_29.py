#!/usr/bin/env python3
"""구글맵 평점(5점 만점) 수집 결과를 마스터 데이터에 반영한다.

입력  : data/source/google_ratings_raw.json (fetch_google_ratings.py 산출물)
대상  : data/source/golf_courses_all_v29.json → briefing.review

- 매칭된 구장: briefing.review = {score_5, count, source: "구글맵 평점", url, place_name, collected_at}
- 매칭 안 된 구장: 옛 티픽 10점 평점은 지운다(5점 기준 혼용 방지). 남길 메모가 있으면 note 만 보존.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
RAW = os.path.join(ROOT, "data", "source", "google_ratings_raw.json")
TODAY = "2026-11-29"


def main() -> None:
    data = json.load(open(SRC, encoding="utf-8"))
    raw = json.load(open(RAW, encoding="utf-8"))["courses"]

    applied = dropped = 0
    for c in data["courses"]:
        cid = c["course_id"]
        br = c.setdefault("briefing", {})
        m = (raw.get(cid) or {}).get("match")
        old = br.get("review") or {}
        if m:
            url = m.get("maps_url") or ""
            br["review"] = {
                "score_5": round(float(m["rating"]), 1),
                "count": int(m["rating_count"]),
                "source": "구글맵 평점",
                "url": url,
                "place_name": m.get("place_name"),
                "collected_at": TODAY,
            }
            applied += 1
        else:
            if old:
                note = old.get("note")
                if note and "/10" not in str(note):
                    br["review"] = {"note": note}
                else:
                    br.pop("review", None)
                dropped += 1

    ds = data["dataset"]
    ds["version"] = "2.9.19"
    ds["master_version"] = "2.9.19 (2026-11-29 — 540곳 구글맵 평점(5점 만점) 전수 적용)"
    ds["built_at"] = f"{TODAY}T16:10:00+09:00"
    ms = ds.setdefault("merge_sources", [])
    ms.append({
        "id": "google_ratings_2026_11_29",
        "file": "data/source/google_ratings_raw.json",
        "desc": "540곳 구글맵 평점(5점 만점)·리뷰 수 수집 — Google Maps 출처만, 마스터 좌표 거리·이름 유사도 검증",
        "applied": applied,
    })

    json.dump(data, open(SRC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"적용 {applied}곳 · 평점 없음 {dropped}곳")


if __name__ == "__main__":
    main()
