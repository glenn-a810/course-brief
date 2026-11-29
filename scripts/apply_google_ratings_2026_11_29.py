#!/usr/bin/env python3
"""구글맵 평점(5점 만점) 수집 결과를 마스터 데이터에 반영한다.

입력  : data/source/google_ratings_raw.json (fetch_google_ratings.py 산출물)
대상  : data/source/golf_courses_all_v29.json → briefing.review

- 매칭된 구장: briefing.review = {score_5, count, source: "구글맵 평점", url, place_name, collected_at}
- 매칭 안 된 구장: 옛 티픽 10점 평점은 지운다(5점 기준 혼용 방지). 남길 메모가 있으면 note 만 보존.
"""
from __future__ import annotations

import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
RAW = os.path.join(ROOT, "data", "source", "google_ratings_raw.json")
TODAY = "2026-11-29"


def haversine_km(a, b) -> float:
    (lat1, lng1), (lat2, lng2) = a, b
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def resolve_shared_places(data: dict, raw: dict) -> list[str]:
    """같은 Google 장소를 여러 구장이 가져간 경우 정리한다.

    한 부지에 코스가 여럿인 복합 구장(마스터 좌표가 같은 경우)은 같이 쓰는 게 맞지만,
    마스터 좌표가 500m 넘게 떨어진 서로 다른 구장(한양CC vs 서울CC)이 한 장소를
    가져가면 더 가까운 쪽만 남기고 나머지는 평점을 비운다.
    """
    by_course = {c["course_id"]: c for c in data["courses"]}
    groups: dict[str, list[str]] = {}
    for cid, rec in raw.items():
        m = rec.get("match") or {}
        pid = m.get("place_id")
        if pid:
            groups.setdefault(pid, []).append(cid)
    dropped: list[str] = []
    for pid, ids in groups.items():
        if len(ids) < 2:
            continue
        def coord(cid: str):
            m = by_course[cid]["master"]
            return (m.get("lat") or 0.0, m.get("lng") or 0.0)
        ids.sort(key=lambda cid: raw[cid]["match"]["distance_km"])
        keeper = ids[0]
        for cid in ids[1:]:
            if haversine_km(coord(keeper), coord(cid)) > 0.5:
                raw[cid]["match"] = None
                raw[cid]["dropped"] = f"같은 Google 장소({raw[keeper]['match']['place_name']})를 {by_course[keeper]['master']['name']} 가 사용"
                dropped.append(f"{by_course[cid]['master']['name']} ({by_course[keeper]['master']['name']}와 공유)")
    return dropped


def main() -> None:
    data = json.load(open(SRC, encoding="utf-8"))
    raw = json.load(open(RAW, encoding="utf-8"))["courses"]
    shared = resolve_shared_places(data, raw)
    if shared:
        print("공유 장소 정리:", ", ".join(shared))
        with open(RAW, encoding="utf-8") as f:
            raw_doc = json.load(f)
        raw_doc["courses"] = raw
        with open(RAW, "w", encoding="utf-8") as f:
            json.dump(raw_doc, f, ensure_ascii=False, indent=1)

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
