#!/usr/bin/env python3
"""540곳 구글맵 평점(5점 만점) 수집기.

`maps places "<구장명> <시도> <시군구>" --country KR --limit 5` 로 후보를 받아
Google Maps 출처 + 좌표 거리 + 이름 유사도로 골프장 본체만 골라 평점을 기록한다.

사용:
  python3 scripts/fetch_google_ratings.py                # 전체 수집(캐시 사용)
  python3 scripts/fetch_google_ratings.py --limit 30     # 앞 30곳만
  python3 scripts/fetch_google_ratings.py --workers 8
  python3 scripts/fetch_google_ratings.py --refresh      # 캐시 무시하고 재조회
  python3 scripts/fetch_google_ratings.py --report       # 수집 결과 요약만

결과:
  data/source/google_ratings_raw.json  — 구장별 후보·선택·매칭 근거(감사용)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import math
import os
import random
import re
import subprocess
import sys
import threading
import time
import unicodedata
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
RAW = os.path.join(ROOT, "data", "source", "google_ratings_raw.json")

COLLECTED_AT = "2026-11-29"

# 오매칭 차단: 골프장 본체가 아닌 시설 이름 조각
EXCLUDE_PAT = re.compile(
    r"연습장|스크린|실내골프|충전소|주차|식당|카페|커피|베이커리|편의점|렌탈|장비|샵|프로숍|"
    r"호텔|모텔|콘도|펜션|낚시|승마|수영|테니스|피트니스|부동산|분양|공인중개|건설|시행|"
    r"골프용품|의류|마트|약국|정형외과|의원|주유|세차|버스정류|정류장|클럽하우스|clubhouse|"
    r"안내$|매표소|입구$|정문$|후문$|항$|해수욕장|전망대|박물관|느티나무|터미널|공원$"
)
# 골프장 본체임을 시사하는 이름 조각(영문 표기 구장 대응)
GOLF_HINT = re.compile(r"골프|컨트리|cc|gc|country ?club|golf|links|cc\b", re.I)
# 이름 비교 때 의미 없는 조각
NOISE = [
    "주식회사", "(주)", "㈜", "유한회사", "(유)", "골프앤리조트", "골프&리조트",
    "컨트리클럽", "골프클럽", "골프장", "골프코스", "골프리조트", "리조트", "cc", "gc", "c.c",
]


def norm_name(name: str) -> str:
    s = unicodedata.normalize("NFKC", name or "").lower()
    s = re.sub(r"[\s\-_·.,'\"()\[\]{}&+/]", "", s)
    return s


def core_name(name: str) -> str:
    """수식어(컨트리클럽·리조트 등)를 뗀 핵심 이름."""
    s = norm_name(name)
    for noise in NOISE:
        n = norm_name(noise)
        if n and s.endswith(n) and len(s) > len(n) + 1:
            s = s[: -len(n)]
    return s


def haversine_km(lat1, lng1, lat2, lng2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def sim(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def name_score(course_name: str, variants: list[str], place_name: str) -> tuple[float, str]:
    """가장 잘 맞는 이름 조합의 유사도와 근거 라벨.

    핵심 이름(core)으로 비교한다 — '컨트리클럽' 같은 공통 수식어가 짧은 이름끼리의
    유사도를 부풀려 다른 구장을 끌어오는 것을 막는다(서울CC vs 고양컨트리클럽).
    2~3자 핵심 이름(광주·화순)은 정확히 같을 때만 인정한다.
    """
    pn, pc = norm_name(place_name), core_name(place_name)
    best, how = 0.0, ""
    for raw in [course_name, *variants]:
        cn, cc = norm_name(raw), core_name(raw)
        if not cn:
            continue
        if cn == pn or (cc and cc == pc and len(cc) >= 2):
            return 1.0, "동일"
        if cc and pc:
            short, long_ = (cc, pc) if len(cc) <= len(pc) else (pc, cc)
            if short in long_ and len(short) >= 3:
                r = len(short) / len(long_)
                if r >= 0.6:
                    v = 0.9 * r + 0.1
                    if v > best:
                        best, how = v, "포함"
            if len(cc) >= 4 and len(pc) >= 4:
                v = sim(cc, pc)
                if v > best:
                    best, how = v, "유사"
    return best, how


def query_variants(name: str, variants: list[str]) -> list[str]:
    """1차 조회에 못 찾았을 때 시도할 표기 변형."""
    out: list[str] = []
    base = [name, *variants]
    for raw in base:
        if not raw:
            continue
        out.append(raw)
        v = raw
        if "골프클럽" in v:
            out.append(v.replace("골프클럽", "CC"))
            out.append(v.replace("골프클럽", "컨트리클럽"))
        if "컨트리클럽" in v:
            out.append(v.replace("컨트리클럽", "CC"))
        if re.search(r"\bCC\b|CC$", v):
            out.append(re.sub(r"CC$|\bCC\b", "컨트리클럽", v))
        if "GC" in v:
            out.append(v.replace("GC", "골프클럽"))
        if "골프장" in v:
            out.append(v.replace("골프장", ""))
    seen, res = set(), []
    for v in out:
        v = v.strip()
        k = norm_name(v)
        if v and k and k not in seen:
            seen.add(k)
            res.append(v)
    return res


def run_maps(query: str, limit: int = 5, retries: int = 3) -> tuple[list[dict], str | None]:
    last_err = None
    for attempt in range(retries + 1):
        try:
            time.sleep(random.uniform(0.15, 0.4))  # 호출 간격을 흔들어 순간 한도에 걸리지 않게
            p = subprocess.run(
                ["maps", "places", query, "--country", "KR", "--limit", str(limit)],
                capture_output=True, text=True, timeout=45,
            )
            out = (p.stdout or "").strip()
            if not out:
                last_err = f"empty stdout (rc={p.returncode}) {p.stderr[:120]}"
            else:
                data = json.loads(out)
                if data.get("ok"):
                    return data.get("data", {}).get("places", []) or [], None
                code = data.get("code")
                last_err = f"{code}: {data.get('message')}"
                if code == "unavailable":
                    # 공급자 일시 차단 — 길게 쉬었다 다시
                    time.sleep(6 * (attempt + 1) + random.uniform(0, 3))
                    continue
                if code not in ("rate_limited", "rate_limit", "timeout", "internal"):
                    return [], last_err
        except subprocess.TimeoutExpired:
            last_err = "timeout"
        except Exception as e:  # noqa: BLE001
            last_err = f"{type(e).__name__}: {e}"
        time.sleep(1.5 * (attempt + 1))
    return [], last_err


def pick(course: dict, places: list[dict]) -> dict | None:
    """Google Maps 후보 중 골프장 본체 하나를 고른다.

    판정은 세 갈래다.
      1) 이름이 맞는다(nsim>=0.55) — 거리 5km(거의 같음)/3km 이내
      2) 영어 이름 구장 — 좌표 1.5km 이내 + 골프시설 표지(golf/CC/links…) 
      3) 이름을 못 알아봐도 좌표가 사실상 같은 곳(<=0.6km) — 마스터 좌표가 곧 구장이라
         같은 자리의 Google 장소는 같은 시설로 본다(식당·충전소·클럽하우스는 제외 목록에서 걸러짐)
    """
    m = course.get("master") or {}
    lat, lng = m.get("lat"), m.get("lng")
    name = m.get("name") or ""
    variants = [v for v in (m.get("name_variants") or []) if v and v != name]
    best = None
    for p in places:
        if p.get("source") != "Google Maps":
            continue
        pname = p.get("name") or ""
        if p.get("rating") is None:
            continue  # 평점이 없으면 쓸 수 없다 — 이름이 더 비슷해도 건너뛴다
        plat, plng = p.get("latitude"), p.get("longitude")
        if lat is None or lng is None or plat is None or plng is None:
            continue
        dist = haversine_km(lat, lng, plat, plng)
        nsim, how = name_score(name, variants, pname)
        if EXCLUDE_PAT.search(pname):
            # 이름이 확실히 같은 '클럽하우스' 항목만 예외(구장 본체 항목이 따로 없을 때)
            clubhouse = ("클럽하우스" in pname) or ("clubhouse" in pname.lower())
            if not (clubhouse and nsim >= 0.6):
                continue
        hint = bool(GOLF_HINT.search(pname))
        count = int(p.get("rating_count") or 0)
        bonus = min(count, 3000) / 3000 * 0.06
        # 마스터 좌표와 사실상 같은 지점의 항목은 같은 시설로 본다 —
        # 이름만 비슷한 원거리 중복 등록(우리골프클럽 2.5·2건, 2.6km)보다 우선한다.
        if dist <= 0.15:
            bonus += 0.7
        if nsim >= 0.55:
            # 이름이 맞는다 — 단, 느슨한 유사도(0.9 미만)는 골프시설 표지를 요구한다
            if nsim < 0.9 and not hint:
                continue
            limit_km = 3.0 if nsim >= 0.85 else 2.5
            if dist > limit_km:
                continue
            score = nsim * 2.0 - dist * 0.15 + bonus
            if ("클럽하우스" in pname) or ("clubhouse" in pname.lower()):
                score = min(score, 0.68)  # 본체 항목이 있으면 그쪽이 이긴다
        elif dist <= 0.6:
            # 좌표가 같은 자리 — 이름 표기 차이(영문·개칭)를 좌표로 메운다
            how = "좌표근접"
            score = 0.9 - dist * 0.3 + (0.05 if hint else 0.0) + bonus
        elif dist <= 1.5 and hint:
            how = "좌표근접(골프표지)"
            score = 0.7 - dist * 0.2
        else:
            continue
        cand = {
            "rating": p.get("rating"),
            "rating_count": p.get("rating_count"),
            "place_name": pname,
            "place_id": p.get("place_id"),
            "maps_url": p.get("maps_url"),
            "distance_km": round(dist, 2),
            "name_sim": round(nsim, 3),
            "name_match": how,
            "business_status": p.get("business_status"),
            "score": round(score, 3),
        }
        if best is None or cand["score"] > best["score"]:
            best = cand
    if best is None or best.get("rating") is None:
        return None
    rc = best.get("rating_count")
    if rc is None or int(rc) < 1:
        return None
    return best


def fetch_one(course: dict, refresh: bool, cache: dict, lock: threading.Lock) -> dict:
    cid = course["course_id"]
    m = course.get("master") or {}
    if not refresh and cid in cache:
        return cache[cid]
    name = m.get("name") or ""
    variants = [v for v in (m.get("name_variants") or []) if v]
    region = (m.get("region") or {})
    loc = " ".join(x for x in [region.get("sido_short") or region.get("sido_name"), region.get("sigungu_name")] if x)
    rec: dict = {"course_id": cid, "name": name, "query": None, "attempts": [], "match": None, "error": None}
    tried = set()
    match = None
    for qi, qname in enumerate(query_variants(name, variants)):
        q = f"{qname} {loc}".strip()
        if norm_name(q) in tried:
            continue
        tried.add(norm_name(q))
        places, err = run_maps(q)
        att = {"query": q, "candidates": len(places), "google": sum(1 for p in places if p.get("source") == "Google Maps")}
        if err:
            att["error"] = err
            rec["error"] = err
        rec["attempts"].append(att)
        if rec["query"] is None:
            rec["query"] = q
        match = pick(course, places)
        if match:
            break
        if qi >= 3:  # 변형은 최대 4회까지만(호출 절약)
            break
    rec["match"] = match
    with lock:
        cache[cid] = rec
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--only-missing", action="store_true", help="매칭 실패·오류로 끝난 구장만 다시 조회")
    ap.add_argument("--out", default=RAW)
    args = ap.parse_args()

    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    courses = data["courses"]
    if args.limit:
        courses = courses[: args.limit]

    cache: dict = {}
    if os.path.exists(args.out):
        try:
            with open(args.out, encoding="utf-8") as f:
                cache = json.load(f).get("courses", {})
        except Exception:  # noqa: BLE001
            cache = {}

    if args.only_missing:
        courses = [c for c in courses if not (cache.get(c["course_id"]) or {}).get("match")]
        print(f"재조회 대상 {len(courses)}곳")

    if not args.report:
        lock = threading.Lock()
        done = 0
        t0 = time.time()
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(fetch_one, c, args.refresh or args.only_missing, cache, lock): c for c in courses}
            for fut in cf.as_completed(futs):
                done += 1
                if done % 25 == 0 or done == len(courses):
                    matched = sum(1 for r in cache.values() if r.get("match"))
                    print(f"  {done}/{len(courses)} · 매칭 {matched} · {time.time()-t0:.0f}s", flush=True)
                fut.result()
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({
                "dataset": {"name": "구글맵 평점 수집 원본", "collected_at": COLLECTED_AT,
                            "method": "maps places --country KR --limit 5 (Google Maps 출처만, 좌표 거리·이름 유사도 검증)",
                            "courses": len(cache)},
                "courses": cache,
            }, f, ensure_ascii=False, indent=1)

    allc = json.load(open(SRC, encoding="utf-8"))["courses"] if args.report else courses
    matched = [c for c in allc if (cache.get(c["course_id"]) or {}).get("match")]
    print(f"\n총 {len(allc)}곳 · 매칭 {len(matched)}곳 · 미매칭 {len(allc)-len(matched)}곳")
    low = [c for c in matched if (cache[c["course_id"]]["match"]["name_sim"] < 0.8 or cache[c["course_id"]]["match"]["distance_km"] > 2.5)]
    print(f"저신뢰(유사도<0.8 또는 거리>2.5km): {len(low)}곳")
    for c in low[:40]:
        m = cache[c["course_id"]]["match"]
        print(f"  {c['course_id']} {c['master']['name']} → {m['place_name']} sim={m['name_sim']} d={m['distance_km']}km ★{m['rating']}({m['rating_count']})")


if __name__ == "__main__":
    main()
