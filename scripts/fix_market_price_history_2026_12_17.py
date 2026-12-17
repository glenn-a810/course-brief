#!/usr/bin/env python3
"""관측최저가 이력 정정 — 해비치 컨트리클럽(남양주) 제주 해비치 오귀속 8건 제거.

배경
  `data/v29/market_price_history/2026-12.json` 의 `kr-golf-0116`(해비치 컨트리클럽, 경기 남양주시)
  2026-12-10~12-17 8일 기록은 남양주 해비치의 시세가 아니라 **제주 해비치** 페이지에서 들어온
  값이다(주중 110,000 / 주말 140,000, 출처 `인원(카카오골프·티스캐너 티타임)`,
  URL `https://inwon.kr/c/k423?d=…`).

  - 남양주 해비치의 inwon.kr 페이지는 `k49` 이며 온라인 예약 서비스에 빈자리를 올리지 않는다.
    그래서 공개 예약처 관측 최저가가 없고, 상세 `fee.market` 을 `null` 로 비웠다.
  - 12-10~12-16 7일 기록은 이 스크립트로 지운다. 12-17 기록은 고친
    `scripts/record_market_snapshot.py` 를 다시 돌릴 때 '이번 스냅샷에 없는 구장은 그날 기록에서
    삭제' 로직이 자동으로 지우는지 확인한다(수동 삭제하지 않는다).
  - 같은 8일을 `market_price_history/corrections.json` 의 `removed` 에 사유와 함께 남긴다.

  python3 scripts/fix_market_price_history_2026_12_17.py            # 미리보기
  python3 scripts/fix_market_price_history_2026_12_17.py --apply    # 파일 반영
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "data", "v29", "market_price_history")
KST = timezone(timedelta(hours=9))

COURSE_ID = "kr-golf-0116"
COURSE_NAME = "해비치 컨트리클럽"

# 수동으로 지우는 날짜 → 제거 전 값(weekday, weekend). 값까지 맞아야 지운다.
# 12-17 은 고친 record_market_snapshot.py 재실행이 자동 삭제하는지 확인한다.
REMOVALS: dict[str, tuple[int, int]] = {
    "2026-12-10": (110000, 150000),
    "2026-12-11": (110000, 150000),
    "2026-12-12": (110000, 150000),
    "2026-12-13": (110000, 140000),
    "2026-12-14": (110000, 140000),
    "2026-12-15": (110000, 140000),
    "2026-12-16": (110000, 140000),
}
AUTO_REMOVED_BY_SNAPSHOT = "2026-12-17"

CORRECTION_DATES = [
    "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13",
    "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17",
]
CORRECTION_REASON = "inwon.kr k423(해비치컨트리클럽 제주) 오귀속 — 남양주 해비치 페이지는 k49이며 온라인 예약 빈자리 없음"
CORRECTION_FIXED_ON = "2026-12-17"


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

    month_path = os.path.join(HISTORY, "2026-12.json")
    doc = load(month_path)

    # 1) 지우기 전 값 확인 — 하나라도 다르면 중단한다(다른 작업이 먼저 손댄 경우).
    problems: list[str] = []
    for day, expect in REMOVALS.items():
        rec = (doc.get("days") or {}).get(day, {}).get(COURSE_ID)
        if rec is None:
            problems.append(f"{COURSE_ID} {day}: 기록 없음")
            continue
        got = (rec.get("weekday"), rec.get("weekend"))
        if got != expect:
            problems.append(f"{COURSE_ID} {day}: 값이 다름 {got} ≠ {expect}")
        if rec.get("source") != "인원(카카오골프·티스캐너 티타임)":
            problems.append(f"{COURSE_ID} {day}: 출처가 다름 {rec.get('source')!r}")
    auto = (doc.get("days") or {}).get(AUTO_REMOVED_BY_SNAPSHOT, {}).get(COURSE_ID)
    if auto is None:
        problems.append(f"{COURSE_ID} {AUTO_REMOVED_BY_SNAPSHOT}: 자동 삭제 확인 대상 기록이 없음")
    if problems:
        for p in problems:
            print("중단:", p)
        return 2

    # 2) 제거 — 해비치 키만 지운다.
    for day in REMOVALS:
        del doc["days"][day][COURSE_ID]

    # 3) 집계를 다시 센다.
    old = doc["dataset"]["counts"]
    new = recount(doc)
    doc["dataset"]["counts"] = new
    doc["dataset"]["updated_at"] = datetime.now(KST).replace(microsecond=0).isoformat()
    print(
        f"2026-12: 기록 {old['records']}→{new['records']}건 · 코스 {old['courses']}→{new['courses']}곳"
        f" · {old['days']}일→{new['days']}일 · by_day {old['by_day']} → {new['by_day']}"
    )

    # 4) corrections.json — 같은 8일을 정정(제외) 목록에 남긴다(있으면 건너뛴다).
    corr_path = os.path.join(HISTORY, "corrections.json")
    corr = load(corr_path)
    removed = corr.setdefault("removed", [])
    if any(row.get("course_id") == COURSE_ID for row in removed):
        print(f"corrections.json: {COURSE_ID} 항목 이미 있음 — 건너뜀")
    else:
        removed.append({
            "course_id": COURSE_ID,
            "name": COURSE_NAME,
            "dates": CORRECTION_DATES,
            "reason": CORRECTION_REASON,
            "fixed_on": CORRECTION_FIXED_ON,
        })
        print(f"corrections.json: {COURSE_ID} {len(CORRECTION_DATES)}일 추가(총 {len(removed)}개 구장)")
    corr["dataset"]["updated_at"] = datetime.now(KST).replace(microsecond=0).isoformat()

    print("제거", len(REMOVALS), "건(+12-17 자동 삭제 확인)", "· apply" if args.apply else "· preview")
    if args.apply:
        print("저장:", os.path.relpath(month_path, ROOT), f"{write(month_path, doc) / 1024:.0f}KB")
        print("저장:", os.path.relpath(corr_path, ROOT), f"{write(corr_path, corr) / 1024:.1f}KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
