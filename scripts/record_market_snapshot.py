#!/usr/bin/env python3
"""
L3. 관측최저가 일일 스냅샷 — `data/v29/market_price_history/YYYY-MM.json`

구장별 상세(`data/v29/courses/{course_id}.json`)의 관측최저가를 날짜·구장 단위로 남긴다.
'날씨에 따른 그린피 변동' 분석에서 `weather_history` 와 그대로 조인한다(같은 `id` · `date` 구조).

값 우선순위
  1. `fee.market` 의 실거래 관측 최저가 — `weekday_min` → `weekday`, `weekend_min` → `weekend`
     (`source`, `checked_at` 도 함께 옮긴다)
  2. `fee.market` 이 없거나 비어 있고 `fee.weekday_basis`/`fee.weekend_basis` 가 `market` 이면
     `fee.weekday`/`fee.weekend` 를 market 시드로 기록
  3. 그것도 없으면 `index.json` 의 `green_fee.basis == "market"` 인 값(`green_fee.weekday`/`weekend`)을 시드로 기록.
     단, 상세 `fee` 에 `market` 키가 있는데 값이 비어 있으면(명시적 `null` 포함) 상세가 우선이므로
     `index.json` 폴백을 타지 않는다 — 상세에서 지운 오귀속 가격이 다시 끌어와지지 않게.
  → 셋 다 없으면 그 구장은 그날 기록하지 않는다(0 이 아니라 '없음').

기록 규칙
  - 하루에 한 벌: 값이 바뀌지 않아도 그날 값을 남긴다. 날씨와 날짜로 맞물려 봐야 하므로
    `price_history.json`(값이 바뀐 날만)과 달리 매일 기록한다.
  - 같은 날 다시 돌리면 값이 같은 구장은 그대로 두고, 달라진 구장만 갱신한다(멱등).
  - 같은 날 다시 돌렸을 때 이번 스냅샷(`records`)에 없는 구장이 그날 기존 기록에 남아 있으면 삭제한다
    (`removed` 로 집계) — 관측값이 비워진 구장이 그날 이력에 남지 않게.
  - 없는 값은 `null`.
  - 파일은 달마다 하나. `--date` 가 지난달이면 지난달 파일에 쓴다.

사용
  python3 scripts/record_market_snapshot.py                    # 오늘(Asia/Seoul) 기준
  python3 scripts/record_market_snapshot.py --dry-run
  python3 scripts/record_market_snapshot.py --date 2026-11-29
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSES = os.path.join(ROOT, "data", "v29", "courses")
INDEX = os.path.join(ROOT, "data", "v29", "index.json")
OUT_DIR = os.path.join(ROOT, "data", "v29", "market_price_history")
KST = timezone(timedelta(hours=9))
SCHEMA = "coursebrief/market-price-history-1"

NOTE = (
    "관측최저가(예약 채널 실거래 최저가)의 날짜별 기록입니다. 값이 바뀌지 않아도 매일 남겨 "
    "weather_history 와 같은 날짜로 맞물려 볼 수 있게 했습니다. 값이 없는 구장은 기록하지 않습니다."
)


def load_json(path: str, default=None):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, data) -> int:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
        f.write("\n")
    return len(body.encode("utf-8"))


def month_path(day: str) -> str:
    return os.path.join(OUT_DIR, day[:7] + ".json")


def price(value):
    """원 단위 정수로 다듬는다(값이 없으면 None)."""
    if value is None or isinstance(value, bool):
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    if f != f:  # NaN
        return None
    return int(f) if f == int(f) else round(f, 1)


def market_of(detail: dict, idx_row: dict) -> dict | None:
    """구장 하나의 관측최저가 레코드를 만든다. 없으면 None."""
    fee = detail.get("fee") or {}
    m = fee.get("market") if isinstance(fee.get("market"), dict) else None

    weekday = price(m.get("weekday_min")) if m else None
    weekend = price(m.get("weekend_min")) if m else None
    if weekday is not None or weekend is not None:
        rec = {
            "weekday": weekday,
            "weekend": weekend,
            "source": m.get("source"),
            "checked_at": m.get("checked_at") or fee.get("checked_at"),
        }
        return rec

    # 2) fee 단위 basis 가 market 이면 그 요금을 시드로 쓴다
    bases = {str(fee.get("weekday_basis") or ""), str(fee.get("weekend_basis") or "")}
    if "market" in bases:
        w = price(fee.get("weekday")) if fee.get("weekday_basis") == "market" else None
        e = price(fee.get("weekend")) if fee.get("weekend_basis") == "market" else None
        if w is not None or e is not None:
            return {
                "weekday": w,
                "weekend": e,
                "source": "courses.fee (basis=market)",
                "checked_at": fee.get("checked_at"),
            }

    # 상세 fee 에 market 키가 있는데 값이 비어 있으면(명시적 null 포함) 상세가 우선이다.
    # index.json 의 green_fee(basis=market)에 남은 옛 시세를 다시 끌어와 오귀속을 되살리지 않는다.
    if "market" in fee:
        return None

    # 3) index.json 의 green_fee.basis == market 시드
    g = (idx_row or {}).get("green_fee") or {}
    if g.get("basis") == "market":
        w, e = price(g.get("weekday")), price(g.get("weekend"))
        if w is not None or e is not None:
            return {
                "weekday": w,
                "weekend": e,
                "source": "index.json green_fee (basis=market)",
                "checked_at": g.get("as_of") or fee.get("checked_at"),
            }

    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="구장별 관측최저가 일일 스냅샷 기록")
    ap.add_argument("--date", default=None, help="기록 날짜(YYYY-MM-DD). 기본은 오늘(Asia/Seoul)")
    ap.add_argument("--dry-run", action="store_true", help="파일을 쓰지 않고 요약만")
    args = ap.parse_args()

    day = args.date or datetime.now(KST).strftime("%Y-%m-%d")
    idx = load_json(INDEX) if os.path.exists(INDEX) else {"courses": []}
    idxmap = {c.get("id"): c for c in idx.get("courses") or [] if c.get("id")}

    records: dict[str, dict] = {}
    src_count: dict[str, int] = {}
    files = sorted(glob.glob(os.path.join(COURSES, "*.json")))
    for path in files:
        detail = load_json(path)
        cid = detail.get("course_id") or os.path.basename(path)[:-5]
        rec = market_of(detail, idxmap.get(cid))
        if rec is None:
            continue
        records[cid] = rec
        key = str(rec.get("source"))
        src_count[key] = src_count.get(key, 0) + 1

    if not records:
        print("관측최저가 값이 있는 구장이 없습니다.", file=sys.stderr)
        return 2

    path = month_path(day)
    doc = load_json(path) if os.path.exists(path) else {}
    dataset = doc.setdefault("dataset", {})
    dataset.setdefault("schema", SCHEMA)
    dataset.setdefault("created_at", day)
    dataset.setdefault("source", {
        "fields": "courses/{course_id}.json fee.market (weekday_min·weekend_min) → 없으면 fee.weekday_basis/weekend_basis=market → 없으면 index.json green_fee(basis=market)",
        "join": "구장 id(course_id) · 날짜(YYYY-MM-DD) 로 weather_history 와 1:1 조인",
    })
    dataset.setdefault("note", NOTE)
    dataset["updated_at"] = datetime.now(KST).replace(microsecond=0).isoformat()

    days = doc.setdefault("days", {})
    day_map = days.setdefault(day, {})
    added = updated = same = 0
    for cid in sorted(records):
        rec = records[cid]
        old = day_map.get(cid)
        if old is None:
            added += 1
        elif old == rec:
            same += 1
            continue
        else:
            updated += 1
        day_map[cid] = rec
    # 같은 날 재실행 — 이번 스냅샷에 없는 구장(관측값이 비워진 구장)은 그날 기록에서 삭제한다.
    removed_ids = sorted(cid for cid in day_map if cid not in records)
    for cid in removed_ids:
        del day_map[cid]
    removed = len(removed_ids)
    days[day] = {k: day_map[k] for k in sorted(day_map)}

    by_day = {d: len(days[d]) for d in sorted(days)}
    dataset["counts"] = {
        "days": len(by_day),
        "courses": len({cid for d in days for cid in days[d]}),
        "records": sum(by_day.values()),
        "by_day": by_day,
    }
    doc["days"] = {d: days[d] for d in sorted(days)}

    print(f"{day} 관측최저가 — 상세 {len(files)}곳 중 값 있음 {len(records)}곳 "
          f"(새로 {added} · 갱신 {updated} · 그대로 {same} · 삭제 {removed})")
    for src, n in sorted(src_count.items(), key=lambda kv: -kv[1]):
        print(f"  · {src}: {n}곳")
    if removed_ids:
        shown = ", ".join(removed_ids[:20]) + (" …" if len(removed_ids) > 20 else "")
        print(f"  · 삭제 {removed}곳: {shown}")
    if args.dry_run:
        print(f"(dry-run — {os.path.relpath(path, ROOT)} 쓰지 않았습니다)")
        return 0
    size = write_json(path, doc)
    total = dataset["counts"]["records"]
    print(f"저장: {os.path.relpath(path, ROOT)} — {size / 1024:.0f}KB · 누적 {len(by_day)}일 / {total}건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
