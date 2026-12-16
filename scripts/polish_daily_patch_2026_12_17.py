#!/usr/bin/env python3
"""2026-12-17 일일 패치 후처리 — 예약처 URL 교체 되돌리기.

패치가 34곳의 `fee.market.url` 을 티픽골프장 페이지에서 인원(inwon.kr) 페이지로
바꿔 놓았지만 값과 `fee.market.source` 는 그대로다. 그래서 관리자 화면에는
`출처: 티픽골프장` · `확인 2026.12.17` · 링크는 인원 페이지가 함께 뜬다.

2026-12-17 직접 확인한 사실:
  - 값은 티픽 페이지와 일치한다(곤지암 15만·20만, 뉴서울 13만, 무안 10.1만·14.5만,
    그린힐 11만·13만 — 모두 티픽 상단 `평일/주말 최저`와 같다).
  - 새로 붙은 인원 페이지 34곳 중 21곳은 `온라인 예약 서비스에 빈자리를 올리지 않는
    골프장`이라 값의 근거가 없다(곤지암 k110·뉴서울 k410·무안 k341·남촌 k11 등).
  - 나머지는 값이 다른 채널·다른 범위다(그린힐 k105 90,000 vs 110,000,
    아세코 k454 70,000 vs 120,000, 안성베네스트 k4 85,000 vs 75,000, 올림픽 k460 100,000 vs 90,000).

즉 값은 티픽에서 관측한 것인데 링크만 인원으로 바뀌어 근거와 어긋난다. 오늘은 값을
다시 관측한 것이 아니므로(패치가 값을 바꾸지 않았다) 링크를 직전 커밋의 티픽 URL 로
되돌린다. 출처·값·확인일은 그대로 둔다 — 티픽 페이지가 오늘도 같은 상단 최저를 보여 준다.

    python3 scripts/polish_daily_patch_2026_12_17.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
SOURCE_REL = "data/source/golf_courses_all_v29.json"


def head_doc() -> dict:
    out = subprocess.run(
        ["git", "show", f"HEAD:{SOURCE_REL}"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def apply(doc: dict, before: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    old = {c["course_id"]: c for c in before["courses"]}
    log: list[str] = []

    for cid, course in courses.items():
        market = (course.get("fee") or {}).get("market") or {}
        old_market = (old.get(cid, {}).get("fee") or {}).get("market") or {}
        url, old_url = market.get("url"), old_market.get("url")
        if not url or not old_url:
            continue
        if "teepickgolf.com" in old_url and "inwon.kr" in url:
            market["url"] = old_url
            log.append(f"{cid[-4:]} 예약처 URL {url} → {old_url} (값·출처는 티픽 기준)")

    if apply_changes:
        with open(SOURCE, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write("\n")
    return log


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    with open(SOURCE, encoding="utf-8") as f:
        doc = json.load(f)
    log = apply(doc, head_doc(), args.apply)
    for line in log:
        print(line)
    print(f"{len(log)}곳 " + ("저장 완료" if args.apply else "미리보기 — --apply 로 반영"))


if __name__ == "__main__":
    main()
