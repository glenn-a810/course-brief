#!/usr/bin/env python3
"""2026-11-30 골프채 렌탈 8곳 재확인본 병합.

일일 패치의 `rental_providers_patched.json` 을 `data/source/rental_providers_detail.json`
(빌드 소스)에 반영한다. `npm run data:build` 가 이 파일을 읽어
`data/v29/rental_providers.json` 을 다시 만든다.

패치에 없는 필드(예: 제주골프렌탈 `price_headline`)는 기존 값을 유지한다 — 화면에서
빠지면 요금 머리말이 빈칸이 되기 때문이다.

실행: python3 scripts/apply_rental_providers_2026_11_30.py \
        --patch <rental_providers_patched.json> [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DETAIL = os.path.join(ROOT, "data", "source", "rental_providers_detail.json")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch", required=True)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    detail = json.load(open(DETAIL, encoding="utf-8"))
    patch = json.load(open(args.patch, encoding="utf-8"))

    old = {p["id"]: p for p in detail.get("providers") or [] if p.get("id")}
    new = {p["id"]: p for p in patch.get("providers") or [] if p.get("id")}
    if set(old) != set(new):
        print(f"업체 목록이 다릅니다: 기존 {sorted(old)} / 패치 {sorted(new)}")
        return 2

    changes: list[str] = []
    for pid, rec in new.items():
        for key, value in old[pid].items():
            if key not in rec and value is not None:
                rec[key] = value
                changes.append(f"{pid}.{key} 기존값 유지")
        for key, value in rec.items():
            if key in old[pid] and old[pid][key] != value:
                changes.append(f"{pid}.{key}")

    detail["providers"] = [new[p["id"]] for p in detail["providers"] if p.get("id") in new]
    if patch.get("dataset"):
        detail["dataset"] = patch["dataset"]
    if patch.get("summary"):
        detail["summary"] = patch["summary"]

    for c in changes:
        print(" ", c)
    print(f"업체 {len(new)}곳 · 변경 필드 {len(changes)}개")

    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영. 반영 뒤 `npm run data:build`)")
        return 0

    with open(DETAIL, "w", encoding="utf-8") as fp:
        json.dump(detail, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장 완료 — 다음: npm run data:build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
