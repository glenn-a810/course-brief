#!/usr/bin/env python3
"""2026-12-30 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0504 태인CC — 05:42·06:05 수집 때 네이버 예약이 14일 내내 무응답이라
       카카오 12/31 70,000원(1일치)만으로 주중 60,000 → 70,000으로 올라갔으나,
       07:45 KST 오전 재조회에서 네이버 예약이 부분 복구(12/31·1/1~1/4 응답:
       2027.01.04 60,000원 44개, 1/2·1/3 80,000원)돼 창 안 주중 최저가가 다시
       60,000원으로 확인됨 → weekday_min 70,000 → 60,000 되돌림, note(KO/EN/JP)를
       오늘 확인한 날짜·금액으로 다시 씀.

    python3 scripts/polish_daily_patch_2026_12_30.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTE_0504 = {
    "ko": ("공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. 시간대에 따라 달라질 수 있어요. "
           "2027.01.04 평일 티타임이 1인당 60,000원이에요(2027.01.05~2027.01.12 티타임은 아직 올라오지 않았어요). "
           "2026.12.31 평일 티타임은 70,000원, 2027.01.02~2027.01.03 주말 티타임은 80,000원이에요. "
           "공식 공지의 1월 이벤트 그린피(카트 포함)는 평일 80,000원, 주말 100,000원이에요."),
    "en": ("The lowest per-person green fee among 4-player, 18-hole tee times listed on public booking channels. "
           "Prices can vary by time of day. A weekday tee time on 2027.01.04 is KRW 60,000 per player "
           "(tee times for 2027.01.05–2027.01.12 are not listed yet). The weekday tee time on 2026.12.31 is KRW 70,000, "
           "and weekend tee times on 2027.01.02–2027.01.03 are KRW 80,000. "
           "The official January event green fee (cart included) is KRW 80,000 on weekdays and KRW 100,000 on weekends."),
    "jp": ("公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。"
           "時間帯によって変わることがあります。2027.01.04の平日ティータイムは1人あたり60,000ウォンです"
           "（2027.01.05〜2027.01.12のティータイムはまだ掲載されていません）。"
           "2026.12.31の平日ティータイムは70,000ウォン、2027.01.02〜2027.01.03の週末ティータイムは80,000ウォンです。"
           "公式お知らせの1月イベントグリーンフィー（カート込み）は平日80,000ウォン、週末100,000ウォンです。"),
}


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0504 태인CC — 오전 재조회 네이버 복구(1/4 60,000) → 주중 70,000 → 60,000
    c = courses["kr-golf-0504"]
    m = c.setdefault("fee", {}).setdefault("market", {})
    if m.get("weekday_min") == 70000:
        m["weekday_min"] = 60000
        log.append("0504 weekday_min 70000 → 60000 (오전 재조회 네이버 1/4 60,000 확인)")
    if m.get("note") != NOTE_0504["ko"]:
        m["note"] = NOTE_0504["ko"]
        log.append("0504 fee.market.note(ko) 재작성")
    for lang in ("en", "jp"):
        mi = c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {}).setdefault("market", {})
        if mi.get("note") != NOTE_0504[lang]:
            mi["note"] = NOTE_0504[lang]
            log.append(f"0504 fee.market.note({lang}) 재작성")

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
    log = apply(doc, args.apply)
    for line in log:
        print(line)
    print(f"{len(log)}건 " + ("저장 완료" if args.apply else "미리보기 — --apply 로 반영"))


if __name__ == "__main__":
    main()
