#!/usr/bin/env python3
"""관측최저가 관측 이력 정정 — 예약처 코드 오귀속 5곳 41건 제거.

배경
  `data/v29/market_price_history/{YYYY-MM}.json` 은 매일 상세(`fee.market`)를 그날 값으로
  남기는 기록이다(0 이 아니라 '없음'은 기록하지 않음). 2026-11-29~12-12 사이 아래 5곳은
  `fee.market.url` 이 다른 구장의 인원(inwon.kr) 코드를 가리켜, 다른 구장의 실거래 최저가가
  마치 그 구장의 시세인 것처럼 남아 있었다.

    kr-golf-0182 지산퍼블릭(9홀)      k78  → 블루원용인CC(경기 용인·회원제). 인원에 지산퍼블릭
                                            페이지가 없다. 12/07부터 동계휴장.
    kr-golf-0203 서원밸리(18홀)       k30  → 서원힐스CC. 서원밸리 자체 페이지는 k33이며
                                            "온라인 예약 서비스에 빈자리를 올리지 않는" 구장.
    kr-golf-0496 상떼힐CC(6홀 퍼블릭) k331 → 익산CC 18홀 페이지(4인·18홀 기준). 6홀 요금은
                                            로그인·전화 예약만 있어 공개 시세가 없다.
    kr-golf-0184 플라자CC(용인·36홀)  k166 → 설악프라자CC(강원 속초). 플라자용인은 k70.
    kr-golf-0223 캐슬렉스(하남·18홀)  k374 → 캐슬렉스제주(제주 서귀포). 하남 구장은 k53이며
                                            정상 티타임을 올리지 않고 양도 매물만 있다.

  복원 가능성부터 확인했다. 위 5곳 가운데 2026-11-29~12-12 사이에 옳은 예약처에서 그날 값을
  관측한 기록은 저장소·수집 원본 어디에도 없다(플라자CC 는 12-09까지 티픽 값이 있었으나 12-10
  이후 관측이 없어, 그 값을 다른 날짜 기록으로 옮겨 적는 것은 '그날의 관측'이 아니므로 하지 않았다).
  그래서 해당 날짜 기록만 제거하고 0원이나 추정값으로 채우지 않는다.

  손대지 않는 것
    - 오늘(2026-12-14) 상세에서 이미 정정된 값: 플라자CC 130,000/190,000, 캐슬렉스 값 비움.
    - 위 5곳의 정상 관측일(예: 플라자CC·캐슬렉스 2026-12-01~09, 플라자CC 2026-12-14).
    - 그 밖의 모든 구장·날짜 기록.

  python3 scripts/fix_market_price_history_2026_12_14.py            # 미리보기
  python3 scripts/fix_market_price_history_2026_12_14.py --apply    # 파일 반영
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "data", "v29", "market_price_history")
KST = timezone(timedelta(hours=9))

# (course_id, 날짜) → 제거 전 값(weekday, weekend). 값까지 맞아야 지운다.
REMOVALS: dict[str, dict[str, tuple[int | None, int | None]]] = {
    "kr-golf-0182": {
        "2026-11-29": (120000, 200000),
        "2026-11-30": (130000, 200000),
        "2026-12-01": (130000, 200000),
        "2026-12-02": (130000, 200000),
        "2026-12-03": (130000, 200000),
        "2026-12-04": (130000, 200000),
        "2026-12-05": (130000, 200000),
        "2026-12-06": (130000, 200000),
        "2026-12-07": (130000, 200000),
        "2026-12-08": (130000, 200000),
        "2026-12-09": (130000, 200000),
        "2026-12-10": (110000, 160000),
        "2026-12-11": (110000, 160000),
        "2026-12-12": (110000, 160000),
    },
    "kr-golf-0203": {
        "2026-11-29": (130000, 115000),
        "2026-11-30": (80000, 190000),
        "2026-12-01": (120000, 190000),
        "2026-12-02": (120000, 190000),
        "2026-12-03": (120000, 190000),
        "2026-12-04": (120000, 190000),
        "2026-12-05": (120000, 190000),
        "2026-12-06": (120000, 190000),
        "2026-12-07": (120000, 190000),
        "2026-12-08": (120000, 190000),
        "2026-12-09": (120000, 190000),
        "2026-12-10": (80000, 190000),
        "2026-12-11": (80000, 190000),
        "2026-12-12": (110000, 115000),
    },
    "kr-golf-0496": {
        "2026-12-08": (80000, 130000),
        "2026-12-09": (80000, 130000),
        "2026-12-10": (80000, 130000),
        "2026-12-11": (80000, 130000),
        "2026-12-12": (80000, 100000),
    },
    "kr-golf-0184": {
        "2026-12-10": (100000, 144000),
        "2026-12-11": (100000, 144000),
        "2026-12-12": (100000, 144000),
        "2026-12-13": (80000, 100000),
    },
    "kr-golf-0223": {
        "2026-12-10": (120000, 155000),
        "2026-12-11": (120000, 155000),
        "2026-12-12": (120000, 155000),
        "2026-12-13": (120000, 145000),
    },
}


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path: str, doc: dict) -> int:
    body = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
        f.write("\n")
    return len(body.encode("utf-8"))


def recount(doc: dict) -> dict:
    days = doc["days"]
    by_day = {d: len(days[d]) for d in sorted(days)}
    return {
        "days": len(by_day),
        "courses": len({cid for d in days for cid in days[d]}),
        "records": sum(by_day.values()),
        "by_day": by_day,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    docs = {m: load(os.path.join(HISTORY, f"{m}.json")) for m in ("2026-11", "2026-12")}

    # 1) 지우기 전 값 확인 — 하나라도 다르면 중단한다(다른 작업이 먼저 손댄 경우).
    problems: list[str] = []
    for cid, days in REMOVALS.items():
        for day, expect in days.items():
            doc = docs[day[:7]]
            rec = (doc.get("days") or {}).get(day, {}).get(cid)
            if rec is None:
                problems.append(f"{cid} {day}: 기록 없음")
                continue
            got = (rec.get("weekday"), rec.get("weekend"))
            if got != expect:
                problems.append(f"{cid} {day}: 값이 다름 {got} ≠ {expect}")
    if problems:
        for p in problems:
            print("중단:", p)
        return 2

    # 2) 제거
    removed = 0
    for cid, days in REMOVALS.items():
        for day in days:
            doc = docs[day[:7]]
            del doc["days"][day][cid]
            removed += 1

    # 3) 빈 날은 남기지 않는다(기록이 없는 날은 파일에 두지 않음). 키 정렬 유지.
    for m, doc in docs.items():
        before = len(doc["days"])
        doc["days"] = {d: doc["days"][d] for d in sorted(doc["days"]) if doc["days"][d]}
        dropped = before - len(doc["days"])
        old = doc["dataset"]["counts"]
        new = recount(doc)
        doc["dataset"]["counts"] = new
        doc["dataset"]["updated_at"] = datetime.now(KST).replace(microsecond=0).isoformat()
        print(f"{m}: 기록 {old['records']}→{new['records']}건 · 코스 {old['courses']}→{new['courses']}곳"
              f" · {old['days']}일→{new['days']}일" + (f" (빈 날 {dropped}일 제거)" if dropped else ""))

    print("제거", removed, "건", "· apply" if args.apply else "· preview")
    if args.apply:
        for m, doc in docs.items():
            path = os.path.join(HISTORY, f"{m}.json")
            print("저장:", os.path.relpath(path, ROOT), f"{write(path, doc) / 1024:.0f}KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
