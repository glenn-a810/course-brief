#!/usr/bin/env python3
"""2026-11-29 일일 데이터 패치 병합 — 외부 검수본(540곳 중 481곳) 검수 후 반영.

입력: 일일 패치 JSON(구장 id → 변경된 필드만 담은 중첩 구조)
동작: `data/source/golf_courses_all_v29.json` 의 `courses[]` 에 안전하게 딥 머지한다.
  - dict 는 재귀 병합, 스칼라는 값이 있을 때만 덮어쓴다(patch 의 null 로 기존 값을 지우지 않는다).
  - 이미 없는 키에 한해 null 을 그대로 넣는다(예: `alert.period.to = null`).
  - 목록은 패치 값으로 교체하되, `briefing.sources` 는 기존 항목을 보존하고 새 항목만 더한다.
  - 공지 목록에서 게시판 잡음(첨부파일 이미지 파일명 등)은 버린다.
이후 `npm run data:build` 로 `data/v29` 를 다시 만든다(이 스크립트는 v29 를 직접 쓰지 않는다).

실행
  python3 scripts/apply_daily_patch_2026_11_29.py <patch.json>            # 미리보기
  python3 scripts/apply_daily_patch_2026_11_29.py <patch.json> --apply    # 실제 반영
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

JUNK_TITLE = re.compile(r"^(첨부파일|작성일\s*:|홈\s*>)")


def merge(target, patch, path=()):
    """patch 를 target 에 제자리 병합하고 바뀐 경로 목록을 돌려준다."""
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
                # 스칼라를 dict 로 덮는 경우는 계약 위반 — 건너뛴다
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("patch")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    patch = json.load(open(args.patch, encoding="utf-8"))
    doc = json.load(open(SOURCE, encoding="utf-8"))
    by_id = {c["course_id"]: c for c in doc["courses"]}
    unknown = [cid for cid in patch if cid not in by_id]
    if unknown:
        print(f"패치에만 있는 구장 {len(unknown)}곳: {unknown[:10]}")
        return 2

    total_fields = 0
    touched = 0
    for cid, body in patch.items():
        changed = merge(by_id[cid], body)
        if changed:
            touched += 1
            total_fields += len(changed)
    print(f"병합 {touched}곳 · 변경 필드 {total_fields}개")

    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영)")
        return 0

    doc["dataset"]["version"] = "2.9.17"
    doc["dataset"]["built_at"] = "2026-11-29T06:10:00+09:00"
    doc["dataset"]["master_version"] = (
        "2.9.17 (2026-11-29 일일 패치 — 동계 휴장·12월 요금·운영 공지 갱신, 노출 문구 해요체 통일 검수)"
    )
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print(f"저장: {os.path.relpath(SOURCE, ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
