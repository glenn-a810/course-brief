#!/usr/bin/env python3
"""일일 데이터 패치 병합 + 구장별 `meta.normalized_at` 스탬프 (공용).

일일 패치는 `data/source/golf_courses_all_v29.json` 을 고친 뒤 `npm run data:build` 로
`data/v29` 를 다시 만든다. 구장별 `data/v29/courses/{id}.json` 의 `meta.normalized_at` 은
소스에 적힌 값을 그대로 옮겨 오기 때문에, 패치가 이 값을 함께 올려 주지 않으면
새 데이터를 반영하고도 화면의 `데이터 기준`·`수집 {날짜}` 는 옛 날짜로 남는다.

    2026-11-29 회차: 481곳 병합 + 후속 교정으로 493곳이 바뀌었는데 normalized_at 이
    `2026-11-27` 그대로여서 상세 화면이 `2026.11.27 기준` 으로 표시됐다.

그래서 앞으로 일일 패치는 이 스크립트로 병합한다 — **패치로 기록이 실제로 바뀐 구장만**
`meta.normalized_at` 을 그 회차 날짜로 올리고, 무엇을 반영했는지
`meta.daily_patch_YYYY_MM_DD` 에 한 줄 남긴다. 바뀌지 않은 구장의 날짜는 건드리지 않는다
(전체 일괄 스탬프는 "오늘 검수했다"는 거짓 표시가 된다).

사용
  # 1) 패치 파일 병합 — 미리보기(아무것도 쓰지 않는다)
  python3 scripts/apply_daily_patch.py --date 2026-11-30 --patch patch.json --note "동계 휴장·12월 요금 갱신"
  #    실제 반영
  python3 scripts/apply_daily_patch.py --date 2026-11-30 --patch patch.json --note "…" --apply

  # 2) 이미 병합된 회차의 날짜 보정 — `--since` 이후 소스에서 내용이 바뀐 구장만
  python3 scripts/apply_daily_patch.py --date 2026-11-29 --since de019a4 --apply

  # 3) 특정 구장만
  python3 scripts/apply_daily_patch.py --date 2026-11-29 --ids kr-golf-0001,kr-golf-0002 --apply

  `--time` 을 주지 않으면 실행 시각(KST)을 쓴다. 반영 뒤에는 `npm run data:build` 를 실행해
  `data/v29` 를 다시 만든다(이 스크립트는 소스만 고친다).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
SOURCE_REL = "data/source/golf_courses_all_v29.json"
KST = timezone(timedelta(hours=9))

# 공지 목록에서 게시판 잡음(첨부파일 이미지 파일명 등)은 버린다 — 2026-11-29 회차와 같은 규칙
JUNK_TITLE = re.compile(r"^(첨부파일|작성일\s*:|홈\s*>)")


def merge(target: dict, patch: dict, path: tuple[str, ...] = ()) -> list[str]:
    """patch 를 target 에 제자리 병합하고 바뀐 경로 목록을 돌려준다.

    - dict 는 재귀 병합, 스칼라는 값이 있을 때만 덮어쓴다(patch 의 null 로 기존 값을 지우지 않는다).
    - 원래 없던 키에 한해 null 을 그대로 넣는다(예: `alert.period.to = null`).
    - 목록은 패치 값으로 교체하되 `sources` 는 기존 항목을 보존하고 새 항목만 더한다.
    """
    changed: list[str] = []
    for key, value in patch.items():
        p = path + (str(key),)
        if isinstance(value, dict):
            current = target.get(key)
            if not isinstance(current, dict):
                if key not in target or current is None:
                    target[key] = copy.deepcopy(value)
                    changed.append(".".join(p))
                continue
            changed += merge(current, value, p)
            continue
        if value is None:
            if key not in target:
                target[key] = None
                changed.append(".".join(p))
            continue
        if isinstance(value, list):
            if key == "sources" and isinstance(target.get(key), list):
                have = {json.dumps(v, ensure_ascii=False, sort_keys=True) for v in target[key]}
                for item in value:
                    sig = json.dumps(item, ensure_ascii=False, sort_keys=True)
                    if sig not in have:
                        target[key].append(copy.deepcopy(item))
                        have.add(sig)
                        changed.append(".".join(p) + "[+]")
                continue
            if key == "items" and isinstance(target.get(key), list):
                target[key] = [item for item in copy.deepcopy(value)
                               if not (isinstance(item, dict) and JUNK_TITLE.search(str(item.get("title") or "")))]
                changed.append(".".join(p))
                continue
            target[key] = copy.deepcopy(value)
            changed.append(".".join(p))
            continue
        if target.get(key) != value:
            target[key] = value
            changed.append(".".join(p))
    return changed


def content_signature(course: dict) -> str:
    """meta 를 뺀 본문 서명 — '내용이 바뀐 구장'만 골라내는 비교용."""
    body = {k: v for k, v in course.items() if k != "meta"}
    return json.dumps(body, ensure_ascii=False, sort_keys=True)


def changed_since(rev: str, courses: list[dict]) -> list[str]:
    """`rev` 판 소스와 지금 소스를 비교해 본문이 달라진 구장 id."""
    try:
        raw = subprocess.check_output(["git", "show", f"{rev}:{SOURCE_REL}"], cwd=ROOT)
    except subprocess.CalledProcessError:
        raise SystemExit(f"git 에서 {rev}:{SOURCE_REL} 을 읽지 못했습니다.")
    old = {c["course_id"]: c for c in json.loads(raw)["courses"]}
    out = []
    for course in courses:
        cid = course["course_id"]
        prev = old.get(cid)
        if prev is None or content_signature(prev) != content_signature(course):
            out.append(cid)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="일일 패치 병합 + meta.normalized_at 스탬프")
    ap.add_argument("--date", required=True, help="패치 회차 날짜 (YYYY-MM-DD)")
    ap.add_argument("--time", help="시각 (HH:MM, 기본: 실행 시각 KST)")
    ap.add_argument("--patch", help="구장 id → 변경 필드만 담은 패치 JSON")
    ap.add_argument("--since", help="이 git 리비전 이후 본문이 바뀐 구장의 날짜만 올린다")
    ap.add_argument("--ids", help="쉼표로 구분한 구장 id 목록")
    ap.add_argument("--note", help="meta.daily_patch_<날짜> 에 남길 한 줄 (무엇을 반영했는지)")
    ap.add_argument("--apply", action="store_true", help="실제로 파일을 쓴다(없으면 미리보기)")
    args = ap.parse_args()

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        print("--date 는 YYYY-MM-DD 형식이어야 합니다.")
        return 2
    if not (args.patch or args.since or args.ids):
        print("--patch · --since · --ids 중 하나는 필요합니다.")
        return 2
    stamp_time = args.time or datetime.now(KST).strftime("%H:%M")
    if not re.fullmatch(r"\d{2}:\d{2}", stamp_time):
        print("--time 은 HH:MM 형식이어야 합니다.")
        return 2
    stamp = f"{args.date}T{stamp_time}:00+09:00"

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by_id = {c["course_id"]: c for c in doc["courses"]}
    touched: dict[str, list[str]] = {}  # course_id → 바뀐 경로

    # 1) 패치 병합
    if args.patch:
        patch = json.load(open(args.patch, encoding="utf-8"))
        unknown = [cid for cid in patch if cid not in by_id]
        if unknown:
            print(f"패치에만 있는 구장 {len(unknown)}곳: {unknown[:10]}")
            return 2
        for cid, body in patch.items():
            fields = merge(by_id[cid], body)
            if fields:
                touched[cid] = fields

    # 2) 이미 병합된 회차 보정 — 본문이 바뀐 구장
    if args.since:
        for cid in changed_since(args.since, doc["courses"]):
            touched.setdefault(cid, [])

    # 3) 지정 구장
    if args.ids:
        ids = [x.strip() for x in args.ids.split(",") if x.strip()]
        unknown = [x for x in ids if x not in by_id]
        if unknown:
            print(f"없는 구장 id: {unknown[:10]}")
            return 2
        for cid in ids:
            touched.setdefault(cid, [])

    if not touched:
        print("바뀐 구장이 없습니다 — 스탬프할 날짜도 없습니다.")
        return 0

    for cid in touched:
        meta = by_id[cid].setdefault("meta", {})
        meta["normalized_at"] = stamp
        if args.note:
            meta[f"daily_patch_{args.date.replace('-', '_')}"] = args.note

    fields_total = sum(len(v) for v in touched.values())
    print(f"대상 {len(touched)}곳 · 변경 필드 {fields_total}개 · normalized_at → {stamp}")
    print("  예:", ", ".join(sorted(touched)[:8]), "…" if len(touched) > 8 else "")
    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영. 반영 뒤 `npm run data:build` 실행)")
        return 0

    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print(f"저장: {SOURCE_REL}")
    print("다음: npm run data:build  (data/v29 의 구장 JSON·index.json 재생성)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
