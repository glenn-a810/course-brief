#!/usr/bin/env python3
"""2026-11-30 일일 패치 검수 후처리 — 검수에서 걸린 것만 손본다.

일일 패치(`apply_daily_patch.py --date 2026-11-30`)로 병합한 뒤:
  1) 안성W(kr-golf-0124) `fee.market.url` — 티픽 홈 검색 URL(`teepick.co.kr/?golf=…`)로
     들어가 있던 것을 실제 구장 페이지(`teepickgolf.com/course/골프존 안성W`)로 바로잡는다.
  2) 공지 목록에 섞여 화면까지 나가던 수집 잔여물 제목을 걷어 낸다
     (`작성일 :`, `홈 > …` 브레드크럼, `다음글 > … < 이전글 …` 이동 링크, `총 N개의 글…` 카운터).
     한국어 목록과 EN/JP 목록은 같은 순서라 같은 자리를 함께 지운다.
  3) 끝이 `(`로 잘린 제목의 꼬리를 정리한다.
  4) 남남CC(kr-golf-0166) EN/JP 공지 목록이 한국어보다 1건 적어 제목·날짜가 한 칸씩 밀리던 것 —
     빠진 `2026 SUMMER COOL ROUND` 번역을 제자리에 넣는다.
  5) 데이터셋 버전을 2.9.20으로 올린다.

실행: python3 scripts/polish_daily_patch_2026_11_30.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

KST = timezone(timedelta(hours=9))
VERSION = "2.9.20"
MASTER_VERSION = "2.9.20 (2026-11-30 — 일일 패치: 동계 휴장·12월 요금·2·3인·주차 보완, 관측최저가·EN/JP 갱신)"

# 1) 안성W 관측최저가 출처 URL — 실제 구장 페이지(티픽골프장)
MARKET_URL_FIX = {
    "kr-golf-0124": "https://teepickgolf.com/course/%EA%B3%A8%ED%94%84%EC%A1%B4%20%EC%95%88%EC%84%B1W",
}

# 2) 공지 목록에서 버리는 제목 — 게시판 잡음(수집 잔여물)만
JUNK = re.compile(
    r"^\s*(?:작성일\s*:?\s*$|홈\s*>|다음글\s*[>:]|이전글\s*[>:]|총\s*\d+\s*개의\s*글|첨부파일)"
)
# 3) 끝이 `(`로 잘린 제목
TRAILING_PAREN = re.compile(r"\s*\(\s*$")

# 4) 남남CC 공지 번역 누락분 (한국어 3번째 항목)
I18N_INSERT = {
    ("kr-golf-0166", "en"): (2, "2026 Summer Cool Round"),
    ("kr-golf-0166", "jp"): (2, "2026 サマークールラウンド"),
}


def clean_titles(course: dict) -> list[str]:
    """공지 목록의 잡음 제목을 걷어 내고, 손댄 구장 id 를 돌려준다."""
    notes = []
    briefing = course.get("briefing") or {}
    items = (briefing.get("notices") or {}).get("items")
    if not isinstance(items, list):
        return notes

    keep: list[int] = []
    titles: dict[int, str] = {}
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "")
        if JUNK.search(title):
            notes.append(f"공지 잡음 제목 삭제: {title[:40]}")
            continue
        if TRAILING_PAREN.search(title):
            new = TRAILING_PAREN.sub("", title)
            if new:
                item["title"] = new
                notes.append(f"공지 제목 꼬리 정리: {title[:40]} → {new[:40]}")
        keep.append(idx)
        titles[idx] = str(item.get("title") or "")

    if len(keep) == len(items):
        return notes

    briefing["notices"]["items"] = [items[i] for i in keep]
    for lang in ("en", "jp"):
        localized = (((course.get("i18n") or {}).get(lang) or {}).get("briefing") or {})
        litems = (localized.get("notices") or {}).get("items")
        if isinstance(litems, list) and len(litems) == len(items):
            kept = [litems[i] for i in keep]
            # 번역 제목도 같은 꼬리 정리를 적용한다(예: `Caddie fee increase guidance (`)
            for entry in kept:
                if isinstance(entry, dict) and isinstance(entry.get("title"), str):
                    title = entry["title"]
                    fixed = TRAILING_PAREN.sub("", title)
                    if fixed and fixed != title:
                        entry["title"] = fixed
                        notes.append(f"i18n.{lang} 공지 제목 꼬리 정리: {title[:40]}")
            localized["notices"]["items"] = kept
            notes.append(f"i18n.{lang} 공지 목록 같은 자리 삭제")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by_id = {c["course_id"]: c for c in doc["courses"]}
    report: dict[str, list[str]] = {}

    # 1) 관측최저가 URL
    for cid, url in MARKET_URL_FIX.items():
        market = ((by_id.get(cid) or {}).get("fee") or {}).get("market")
        if isinstance(market, dict) and market.get("url") != url:
            report.setdefault(cid, []).append(f"fee.market.url → {url}")
            market["url"] = url

    # 2)·3) 공지 잡음
    for course in doc["courses"]:
        notes = clean_titles(course)
        if notes:
            report.setdefault(course["course_id"], []).extend(notes)

    # 4) 번역 누락 보충
    for (cid, lang), (idx, title) in I18N_INSERT.items():
        course = by_id.get(cid)
        if not course:
            continue
        localized = (((course.get("i18n") or {}).get(lang) or {}).get("briefing") or {})
        litems = (localized.get("notices") or {}).get("items")
        ko = ((course.get("briefing") or {}).get("notices") or {}).get("items") or []
        if not isinstance(litems, list) or len(litems) >= len(ko):
            continue
        if any(str(x.get("title")) == title for x in litems if isinstance(x, dict)):
            continue
        litems.insert(idx, {"title": title})
        report.setdefault(cid, []).append(f"i18n.{lang} 공지 번역 보충: {title}")

    # 5) 버전
    ds = doc.setdefault("dataset", {})
    ds["version"] = VERSION
    ds["master_version"] = MASTER_VERSION
    ds["built_at"] = datetime.now(KST).replace(microsecond=0).isoformat()

    for cid, notes in report.items():
        print(f"{cid}: {'; '.join(notes)}")
    print(f"교정 {len(report)}곳 · 버전 {VERSION}")

    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영. 반영 뒤 `npm run data:build`)")
        return 0

    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장 완료 — 다음: npm run data:build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
