#!/usr/bin/env python3
"""관측최저가 관측 이력 정정 — 오시아노(9홀) 6건 제거.

배경
  `data/v29/market_price_history/{YYYY-MM}.json` 은 매일 상세(`fee.market`)를 그날 값으로
  남기는 기록이다(0 이 아니라 '없음'은 기록하지 않음). 2026-11-29~12-04 기록에 있는
  `kr-golf-0041` 오시아노(전남 해남·9홀 대중제)의 주중 241,000원은 오시아노 코스의 시세가
  아니라 **같은 단지 18홀(파인·비치) 시세**다.

  - 오시아노는 파인비치골프링크스(주식회사 파인비치) 단지 안의 9홀 코스이고, 수집에 쓴
    티픽 `해남 파인비치cc` 페이지는 단지·18홀 기준 관측값을 담는다. 수집 당시 기록에도
    "같은 단지의 파인비치 골프링크스 코스에 올라온 관측 최저가"라고 적혀 있다.
  - 같은 값(241,000원)이 같은 날짜의 파인비치(`kr-golf-0042`) 기록에 이미 들어 있다.
    그래서 파인비치로 옮기거나 중복으로 더하지 않는다.
  - 2026-12-05 상세 정정(`40203825`)에서 이 값을 비우면서 사유를 "예전 값은 같은 단지
    파인비치 18홀 주중 시세"로 남겼고, 12-05 이후 이력에는 0041 기록이 없다.

  복원 근거부터 확인했다. 2026-11-29~12-04 사이 오시아노 9홀 코스·상품의 홀 수·인원·요금
  단위·관측 시점이 모두 맞는 관측 기록은 저장소 이력·수집 원본·보관본 어디에도 없다
  (공개 예약처에 오시아노 9홀 티타임 자체가 올라오지 않는다). 그래서 해당 6건만 제거하고
  0원이나 추정값으로 채우지 않는다. 공식 요금표·현재 가격·과거 날짜로 지금 조회한 화면은
  채움 근거로 쓰지 않았다.

  python3 scripts/fix_market_price_history_2026_12_15.py            # 미리보기
  python3 scripts/fix_market_price_history_2026_12_15.py --apply    # 파일 반영
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "data", "v29", "market_price_history")
KST = timezone(timedelta(hours=9))

COURSE_ID = "kr-golf-0041"

# 날짜 → 제거 전 값(weekday, weekend). 값까지 맞아야 지운다.
REMOVALS: dict[str, tuple[int | None, int | None]] = {
    "2026-11-29": (241000, None),
    "2026-11-30": (241000, None),
    "2026-12-01": (241000, None),
    "2026-12-02": (241000, None),
    "2026-12-03": (241000, None),
    "2026-12-04": (241000, None),
}

# 손대지 않아야 하는 것 — 같은 날짜의 파인비치(18홀) 값이 그대로 있어야 한다.
PIN_BEACH = "kr-golf-0042"
PIN_BEACH_EXPECT = {
    "2026-11-29": (241000, None),
    "2026-11-30": (241000, None),
    "2026-12-01": (241000, None),
    "2026-12-02": (241000, None),
    "2026-12-03": (241000, None),
    "2026-12-04": (241000, None),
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
    for day, expect in REMOVALS.items():
        rec = (docs[day[:7]].get("days") or {}).get(day, {}).get(COURSE_ID)
        if rec is None:
            problems.append(f"{COURSE_ID} {day}: 기록 없음")
            continue
        got = (rec.get("weekday"), rec.get("weekend"))
        if got != expect:
            problems.append(f"{COURSE_ID} {day}: 값이 다름 {got} ≠ {expect}")
        if rec.get("source") != "티픽골프장":
            problems.append(f"{COURSE_ID} {day}: 출처가 다름 {rec.get('source')!r}")
    for day, expect in PIN_BEACH_EXPECT.items():
        rec = (docs[day[:7]].get("days") or {}).get(day, {}).get(PIN_BEACH)
        got = None if rec is None else (rec.get("weekday"), rec.get("weekend"))
        if got != expect:
            problems.append(f"{PIN_BEACH} {day}: 보존 대상 값이 다름 {got} ≠ {expect}")
    if problems:
        for p in problems:
            print("중단:", p)
        return 2

    # 2) 제거 — 오시아노 키만 지운다.
    removed = 0
    for day in REMOVALS:
        del docs[day[:7]]["days"][day][COURSE_ID]
        removed += 1

    # 3) 빈 날은 남기지 않고, 집계를 다시 센다.
    for m, doc in docs.items():
        before = len(doc["days"])
        doc["days"] = {d: doc["days"][d] for d in sorted(doc["days"]) if doc["days"][d]}
        dropped = before - len(doc["days"])
        old = doc["dataset"]["counts"]
        new = recount(doc)
        doc["dataset"]["counts"] = new
        doc["dataset"]["updated_at"] = datetime.now(KST).replace(microsecond=0).isoformat()
        print(
            f"{m}: 기록 {old['records']}→{new['records']}건 · 코스 {old['courses']}→{new['courses']}곳"
            f" · {old['days']}일→{new['days']}일"
            + (f" (빈 날 {dropped}일 제거)" if dropped else "")
            + f" · by_day {old['by_day']} → {new['by_day']}"
        )

    print("제거", removed, "건", "· apply" if args.apply else "· preview")
    if args.apply:
        for m, doc in docs.items():
            path = os.path.join(HISTORY, f"{m}.json")
            print("저장:", os.path.relpath(path, ROOT), f"{write(path, doc) / 1024:.0f}KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
