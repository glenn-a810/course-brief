#!/usr/bin/env python3
"""2026-12-16 일일 패치 후처리 — 공식·공개 1차 출처 대조로 찾은 시세 기준 정정.

1) 마론(0288) — 패치가 관측 최저가를 주중 55,000→115,000, 주말 140,000원으로 올리며
   '얼마 전까지 보이던 아주 싼 티가 사라졌다'고 적었지만, 같은 예약처(인원 k389)를
   2026-12-16 09시경 다시 열어 보면 날짜별 빈자리에 12/16 55,000원~, 12/19·20 80,000원~이
   그대로 올라와 있다(양도 26팀 55,000원~, 티업엔조이 4인 선결제 65,000원~80,000원).
   카드가 말하는 '예약 채널에서 관측된 실거래 최저가' 기준으로 115,000/140,000 은
   관측값이 아니므로(티스캐너 이벤트가 115,000·140,000), 실제 관측 최저가 55,000/80,000 으로
   되돌리고 기준 문구를 다시 적는다.

2) 유니밸리(0316)·에스앤(0280) — 9홀 코스라며 '9홀 기준, 18홀 기준과 다르다'고 적었는데,
   예약처 화면(인원 t437·k464)은 '9홀×2최저가'로 9홀 코스를 두 번 도는 18홀 티타임 가격이다.
   값은 그대로 두고 기준 문구만 18홀(9홀×2) 기준으로 바로잡는다(KO/EN/JP).

    python3 scripts/polish_daily_patch_2026_12_16.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

MARON_NOTE = {
    "ko": (
        "공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. "
        "양도·할인 매물까지 넣어 본 값이라 정상 예약가와 다를 수 있어요."
    ),
    "en": (
        "The lowest per-person green fee among 4-player, 18-hole tee times listed on public "
        "booking channels. Resale and discounted tickets are included, so it can differ from "
        "the standard booking price."
    ),
    "jp": (
        "公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。"
        "譲渡・割引の物件も含むため、通常の予約価格と異なる場合があります。"
    ),
}

NINE_HOLE_NOTE = {
    "ko": (
        "9홀 코스를 두 번 도는 18홀(9홀×2) 4인 티타임 가운데 가장 싼 1인 그린피예요. "
        "9홀 한 번 요금과는 달라요."
    ),
    "en": (
        "The lowest per-person green fee among 4-player tee times for 18 holes (two rounds of the "
        "nine-hole course). It differs from the price of a single nine-hole round."
    ),
    "jp": (
        "9ホールを2回まわる18ホール（9ホール×2）の4人ティータイムのうち、最も安い1人グリーンフィーです。"
        "9ホール1回の料金とは異なります。"
    ),
}


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 마론(0288) 관측 최저가 정정
    maron = courses["kr-golf-0288"]
    market = maron["fee"]["market"]
    before = (market.get("weekday_min"), market.get("weekend_min"))
    market["weekday_min"] = 55000
    market["weekend_min"] = 80000
    market["url"] = "https://inwon.kr/c/k389?d=2026-12-16"
    market["checked_at"] = "2026-12-16"
    market["note"] = MARON_NOTE["ko"]
    for lang in ("en", "jp"):
        maron.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {}).setdefault(
            "market", {}
        )["note"] = MARON_NOTE[lang]
    log.append(f"0288 마론 관측 최저가 {before[0]:,}/{before[1]:,} → 55,000/80,000 (k389 실제 날짜별 최저)")

    # 2) 9홀×2 기준 문구 정정
    for cid, label in (("kr-golf-0316", "0316 유니밸리"), ("kr-golf-0280", "0280 에스앤")):
        course = courses[cid]
        market = course["fee"]["market"]
        market["note"] = NINE_HOLE_NOTE["ko"]
        for lang in ("en", "jp"):
            course.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {}).setdefault(
                "market", {}
            )["note"] = NINE_HOLE_NOTE[lang]
        log.append(f"{label} 관측 최저가 기준 문구를 18홀(9홀×2) 기준으로 정정")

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
    for line in apply(doc, args.apply):
        print(line)
    print("저장 완료" if args.apply else "미리보기 — --apply 로 반영")


if __name__ == "__main__":
    main()
