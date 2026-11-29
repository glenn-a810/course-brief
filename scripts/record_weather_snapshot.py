#!/usr/bin/env python3
"""
L3. 일일 날씨 스냅샷 — `data/v29/weather_history/YYYY-MM.json`

좌표가 있는 구장 전부를 Open-Meteo 무료 Forecast API 로 배치 조회해
  · 어제  = 관측·재분석 확정치  `kind: "observed"`
  · 오늘  = 예보치              `kind: "forecast"`
를 날짜 · 구장 단위로 남긴다. 나중에 '날씨에 따른 그린피 변동' 같은 분석에 쓴다.

기록 규칙
  - 하루에 한 벌: 그 날짜의 좌표 보유 구장 전부를 남긴다(빈 구간을 만들지 않는다).
  - 멱등: 이미 그 날짜에 `observed` 가 있으면 덮어쓰지 않는다.
    어제 남겨 둔 `forecast` 는 다음 실행에서 `observed` 로 확정 갱신된다(예보 → 확정).
    같은 날 재실행하면 오늘의 `forecast` 만 새 예보로 바뀐다.
  - 값이 없는 항목은 `null` (0 이 아니다). 데이터 원칙과 같다.
  - 파일은 달마다 하나. 어제가 지난달이면 지난달 파일에 쓴다.
  - `price_history.json` 과는 `id` · `date` 로 조인한다.

사용
  python3 scripts/record_weather_snapshot.py                    # 오늘(Asia/Seoul) 기준
  python3 scripts/record_weather_snapshot.py --dry-run          # 쓰지 않고 요약만
  python3 scripts/record_weather_snapshot.py --date 2026-11-29  # 그 날을 '오늘'로 보고 기록
  python3 scripts/record_weather_snapshot.py --batch-size 40 --sleep 1
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date as Date
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "data", "v29", "index.json")
OUT_DIR = os.path.join(ROOT, "data", "v29", "weather_history")
KST = timezone(timedelta(hours=9))
SCHEMA = "coursebrief/weather-history-1"

API = "https://api.open-meteo.com/v1/forecast"
DAILY = [
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "sunrise",
    "sunset",
]
# API 변수 → 파일 필드
FIELD = {
    "weather_code": "weather_code",
    "temperature_2m_max": "temp_max",
    "temperature_2m_min": "temp_min",
    "precipitation_sum": "precip_mm",
    "precipitation_probability_max": "precip_prob_max",
    "wind_speed_10m_max": "wind_max_kmh",
    "sunrise": "sunrise",
    "sunset": "sunset",
}
UNITS = {
    "temp_max": "°C",
    "temp_min": "°C",
    "precip_mm": "mm (그날 누적)",
    "precip_prob_max": "% (그날 최대)",
    "wind_max_kmh": "km/h (그날 최대)",
    "sunrise": "HH:MM Asia/Seoul",
    "sunset": "HH:MM Asia/Seoul",
}
NOTE = (
    "지난 날짜는 관측·재분석 확정치(observed), 당일은 예보치(forecast)입니다. "
    "예보치는 다음 실행에서 observed 로 확정 갱신됩니다. 값이 없는 항목은 null 입니다."
)


# ---------------------------------------------------------------- helpers

def load_json(path: str, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, data) -> int:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
        f.write("\n")
    return len(body.encode("utf-8"))


def month_path(d: str) -> str:
    return os.path.join(OUT_DIR, d[:7] + ".json")


def hour_min(iso) -> str | None:
    """'2026-11-28T07:25' → '07:25' (날짜는 레코드 키에 이미 있다)"""
    if not iso or not isinstance(iso, str) or "T" not in iso:
        return None
    return iso.split("T", 1)[1][:5]


def num(value, digits: int = 1):
    if value is None:
        return None
    try:
        return round(float(value), digits)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- API

def fetch_batch(coords: list[tuple[str, float, float]], base_date: Date,
                timeout: float, attempts: int = 4) -> dict:
    """좌표 묶음을 한 번에 조회해 {course_id: {날짜: {필드}}} 를 돌려준다."""
    q = {
        "latitude": ",".join(f"{lat:.4f}" for _, lat, _ in coords),
        "longitude": ",".join(f"{lng:.4f}" for _, _, lng in coords),
        "daily": ",".join(DAILY),
        "timezone": "Asia/Seoul",
        "past_days": "2",
        "forecast_days": "1",
    }
    url = API + "?" + urllib.parse.urlencode(q, safe=",")
    req = urllib.request.Request(url, headers={"User-Agent": "coursebrief-weather/1 (/data)"})

    delay = 2.0
    last: Exception | None = None
    for i in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                payload = json.loads(res.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504) and i < attempts - 1:
                wait = float(exc.headers.get("Retry-After") or delay)
                print(f"  · HTTP {exc.code} — {wait:.0f}s 뒤 재시도", file=sys.stderr)
                time.sleep(min(wait, 30.0))
                delay *= 2
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
            if i < attempts - 1:
                print(f"  · {type(exc).__name__} — {delay:.0f}s 뒤 재시도", file=sys.stderr)
                time.sleep(delay)
                delay *= 2
                continue
            raise
    else:  # pragma: no cover
        raise RuntimeError(f"요청 실패: {last}")

    # 좌표를 하나만 넘기면 dict, 여럿이면 list 로 온다(순서는 요청 순서).
    blocks = payload if isinstance(payload, list) else [payload]
    if len(blocks) != len(coords):
        raise ValueError(f"응답 개수 불일치: 좌표 {len(coords)} / 응답 {len(blocks)}")

    yesterday = (base_date - timedelta(days=1)).isoformat()
    today = base_date.isoformat()
    wanted = {yesterday: "observed", today: "forecast"}

    out: dict = {}
    for (cid, _, _), block in zip(coords, blocks):
        daily = (block or {}).get("daily") or {}
        times = daily.get("time") or []
        per_date: dict = {}
        for idx, day in enumerate(times):
            kind = wanted.get(day)
            if not kind:
                continue  # past_days=2 가 주는 그제(그저께)는 쓰지 않는다
            rec = {}
            for api_name, field in FIELD.items():
                values = daily.get(api_name) or []
                raw = values[idx] if idx < len(values) else None
                if field in ("sunrise", "sunset"):
                    rec[field] = hour_min(raw)
                elif field == "weather_code":
                    rec[field] = None if raw is None else int(raw)
                elif field == "precip_prob_max":
                    rec[field] = None if raw is None else int(round(float(raw)))
                else:
                    rec[field] = num(raw)
            rec["kind"] = kind
            per_date[day] = rec
        if per_date:
            out[cid] = per_date
    return out


# ---------------------------------------------------------------- merge

def upsert_day(day_map: dict, records: dict) -> tuple[int, int, int]:
    """(새로 씀, 갱신, 그대로 둠) — 이미 observed 인 칸은 건드리지 않는다."""
    added = updated = kept = 0
    for cid in sorted(records):
        rec = records[cid]
        old = day_map.get(cid)
        if old is not None and old.get("kind") == "observed":
            kept += 1  # 확정치는 덮어쓰지 않는다(멱등)
            continue
        if old is None:
            added += 1
        elif old != rec:
            updated += 1
        else:
            kept += 1
        day_map[cid] = rec
    return added, updated, kept


def main() -> int:
    ap = argparse.ArgumentParser(description="구장별 일일 날씨 스냅샷 기록")
    ap.add_argument("--date", default=None, help="'오늘'로 볼 날짜(YYYY-MM-DD). 기본은 오늘(Asia/Seoul)")
    ap.add_argument("--dry-run", action="store_true", help="파일을 쓰지 않고 요약만")
    ap.add_argument("--batch-size", type=int, default=50, help="한 요청에 묶을 좌표 수(기본 50)")
    ap.add_argument("--sleep", type=float, default=0.6, help="묶음 사이 대기 초(기본 0.6)")
    ap.add_argument("--timeout", type=float, default=60.0, help="요청 타임아웃 초(기본 60)")
    args = ap.parse_args()

    base = Date.fromisoformat(args.date) if args.date else datetime.now(KST).date()
    yesterday = base - timedelta(days=1)

    index = load_json(INDEX) or {}
    courses = index.get("courses") or []
    targets = [
        (str(c["id"]), float(c["lat"]), float(c["lng"]))
        for c in courses
        if c.get("id") and c.get("lat") is not None and c.get("lng") is not None
    ]
    if not targets:
        print("좌표가 있는 구장이 없습니다.", file=sys.stderr)
        return 2
    missing_xy = len(courses) - len(targets)

    print(f"{base} 기준 — 구장 {len(courses)}곳 중 좌표 보유 {len(targets)}곳"
          + (f" (좌표 없음 {missing_xy}곳 제외)" if missing_xy else ""))
    print(f"조회: 어제 {yesterday} (observed) + 오늘 {base} (forecast) · "
          f"{args.batch_size}곳씩 {((len(targets) - 1) // args.batch_size) + 1}회 요청")

    collected: dict = {yesterday.isoformat(): {}, base.isoformat(): {}}
    failed: list[tuple[str, str]] = []
    batches = [targets[i:i + args.batch_size] for i in range(0, len(targets), args.batch_size)]
    for n, batch in enumerate(batches, 1):
        try:
            got = fetch_batch(batch, base, args.timeout)
        except Exception as exc:  # 묶음 하나가 죽어도 나머지는 기록한다
            ids = [cid for cid, _, _ in batch]
            failed.extend((cid, f"{type(exc).__name__}: {exc}") for cid in ids)
            print(f"  [{n}/{len(batches)}] 실패 — {type(exc).__name__}: {exc}", file=sys.stderr)
            continue
        for cid, per_date in got.items():
            for day, rec in per_date.items():
                collected[day][cid] = rec
        print(f"  [{n}/{len(batches)}] {len(batch)}곳 → {len(got)}곳 수신")
        if n < len(batches) and args.sleep:
            time.sleep(args.sleep)

    # 요청은 됐지만 그 날짜 값이 비어 있는 구장
    dead = {cid for cid, _ in failed}
    for cid, _, _ in targets:
        if cid in dead:
            continue
        for day in (yesterday.isoformat(), base.isoformat()):
            if cid not in collected[day]:
                failed.append((cid, f"{day} 값 없음(응답 누락)"))
                dead.add(cid)

    # ---- 파일 반영
    written: list[tuple[str, int, int, int, int]] = []
    run_stamp = datetime.now(KST).replace(microsecond=0).isoformat()
    for day in (yesterday.isoformat(), base.isoformat()):
        records = collected[day]
        if not records:
            print(f"  {day}: 받은 값이 없어 건너뜁니다.", file=sys.stderr)
            continue
        path = month_path(day)
        doc = load_json(path) or {}
        dataset = doc.setdefault("dataset", {})
        dataset.setdefault("schema", SCHEMA)
        dataset.setdefault("created_at", day)
        dataset.setdefault("source", {
            "api": "open-meteo.com/v1/forecast",
            "request": "timezone=Asia/Seoul&past_days=2&forecast_days=1",
            "join": "index.json 의 id · 기록 날짜(date)로 price_history.json 과 조인",
        })
        dataset.setdefault("rule", "observed-wins")
        dataset.setdefault("note", NOTE)
        dataset.setdefault("units", UNITS)
        dataset["updated_at"] = run_stamp

        days = doc.setdefault("days", {})
        day_map = days.setdefault(day, {})
        added, updated, kept = upsert_day(day_map, records)
        days[day] = {k: day_map[k] for k in sorted(day_map)}

        # counts — 파일 전체 기준으로 다시 센다
        by_day = {d: len(days[d]) for d in sorted(days)}
        ids = {cid for d in days for cid in days[d]}
        dataset["counts"] = {
            "days": len(by_day),
            "courses": len(ids),
            "records": sum(by_day.values()),
            "by_day": by_day,
        }
        doc["days"] = {d: days[d] for d in sorted(days)}

        written.append((day, added, updated, kept, len(day_map)))
        if args.dry_run:
            print(f"  {day}: 새로 {added} · 갱신 {updated} · 유지 {kept} · 이 날짜 누적 {len(day_map)}곳 "
                  f"(dry-run — {os.path.relpath(path, ROOT)} 쓰지 않음)")
        else:
            size = write_json(path, doc)
            print(f"  {day}: 새로 {added} · 갱신 {updated} · 유지 {kept} · 이 날짜 누적 {len(day_map)}곳 → "
                  f"{os.path.relpath(path, ROOT)} ({size / 1024:.0f}KB)")

    ok_count = len({cid for day in collected for cid in collected[day]})
    print(f"합계 — 구장 {ok_count}/{len(targets)}곳에 값 기록"
          + (f" · 실패 {len(failed)}곳" if failed else ""))
    if failed:
        for cid, why in failed[:10]:
            print(f"  ! {cid}: {why}", file=sys.stderr)
        if len(failed) > 10:
            print(f"  … 외 {len(failed) - 10}곳", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
