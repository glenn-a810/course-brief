#!/usr/bin/env python3
"""2026-12-20 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  1) 0141 양평TPC — 주말 관측최저가 120,000 → 70,000
        패치가 12/25(성탄절·공휴일) 값 120,000원을 주말 최저로 잡았다. 인원(k25) 날짜표의
        순수 토·일은 12/20(일) 70,000원(45팀, 카카오 이벤트 특가)·12/26~27 130,000원이다.
        공휴일가를 뺀 순수 주말 최저로 되돌린다.

  2) 0057 구니컨트리클럽 — 주말 50,000 → 60,000
        패치 주말 값 50,000원은 평일 최저(50,000)와 같은 값으로, 인원(k237) 날짜표와
        어긋난다. 날짜표의 12/20(일) 60,000원·12/26~27 75,000원·1/2 65,000원 가운데
        순수 주말 최저는 60,000원.

  3) 0341 세븐밸리C.C — 주말 70,000 → 85,000
        패치 주말 값 70,000원은 평일 최저(12/21~22 70,000)와 같은 값이다. 인원(k258)
        날짜표의 순수 주말은 12/20(일) 85,000원·12/26 95,000원·1/2 95,000원.

  4) 0445 라비에벨컨트리클럽 — 동계휴장 기간 정정 (KO/EN/JP)
        공식 공지 '동계 기간 휴장 안내' 이미지(2026.12.14 갱신)는 올드코스 동계휴장
        2026.12.21(월)~2027.2.14(일), 유선 문의 미운영 2026.12.28(월)~2027.1.5(화),
        1월 6일(수)부터 문의 가능, "기후에 따라 일정은 다소 변경될 수 있습니다"를 안내한다.
        패치·기존 값(12/28~2/14)은 휴장 시작일을 유선 문의 미운영일과 혼동한 것이라
        기간·요약·상세·확인일을 공지 원문에 맞춘다.

  5) 9홀 단품 기준 정정 — 0101 일산스프링힐스 · 0424 영랑호 · 0437 인터불고원주
        `fee.market.note` 가 '9홀×2(18홀)' 기준이라고 적혀 있으나 값이 9홀 단품과
        9홀×2 를 섞어 쓰거나(0101 주중 50,000=9홀 단품 / 주말 80,000=9홀×2,
        0437 주중 18,000=9홀 단품 / 주말 60,000=9홀×2) 페이지에 9홀×2 티타임이 없는데
        두 배로 만든 값(0424 100,000/120,000)을 넣었다. 인원 날짜표('4인 기준', 9홀 단품)
        값으로 맞추고 note 를 9홀 기준 문구로 바꾼다. `0225` 라비돌은 9홀 단품 값
        (35,000/40,000)을 유지하되 note 를 같은 9홀 기준 문구로 명확히 한다.
          0101  50,000/80,000 → 35,000/45,000 (12/21~24 35,000 · 12/26 45,000)
          0424 100,000/120,000 → 50,000/60,000 (12/21~24 50,000 · 12/26 60,000)
          0437  18,000/60,000 → 18,000/35,000 (12/23 18,000 · 12/26~27 35,000)
          0225  35,000/40,000 유지 (note 만 9홀 기준으로)

    python3 scripts/polish_daily_patch_2026_12_20.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# (course_id, weekday_min, weekend_min) — 순수 주말 / 9홀 단품 기준 정정
MARKET_FIX = {
    "kr-golf-0141": (50000, 70000),   # weekend 120,000 → 70,000
    "kr-golf-0057": (50000, 60000),   # weekend 50,000 → 60,000
    "kr-golf-0341": (70000, 85000),   # weekend 70,000 → 85,000
    "kr-golf-0101": (35000, 45000),   # 9홀 단품 기준
    "kr-golf-0424": (50000, 60000),   # 9홀 단품 기준
    "kr-golf-0437": (18000, 35000),   # 9홀 단품 기준
}

NOTE_9HOLE_SINGLE = {
    "ko": "9홀 규모예요. 공개 예약처에 올라온 티타임 가운데 가장 싼 1인 그린피이며, 18홀 기준과는 달라요.",
    "en": "This is a 9-hole course. The figure is the lowest per-person green fee among tee times listed on public booking channels, on a 9-hole basis, so it is not comparable with 18-hole rates.",
    "jp": "9ホール規模です。公開予約サイトに掲載されているティータイムのうち最も安い1人グリーンフィーで、18ホール基準とは異なります。",
}
NOTE_9HOLE_COURSES = ["kr-golf-0101", "kr-golf-0424", "kr-golf-0437", "kr-golf-0225"]

ALERT_0445 = {
    "ko": {
        "summary": "12월 21일부터 동계휴장이에요(2027년 2월 14일까지)",
        "detail": "올드코스는 2026 시즌을 12월 20일까지 운영하고 12월 21일부터 동계휴장에 들어가요. 2027년 2월 14일까지 쉬고, 기후에 따라 일정이 바뀔 수 있어요. 유선 문의는 12월 28일부터 1월 5일까지 받지 않고 1월 6일부터 가능해요.",
    },
    "en": {
        "summary": "Winter closure from December 21 through February 14, 2027",
        "detail": "The Old Course runs its 2026 season until December 20, then closes for winter from December 21 through February 14, 2027. Dates can shift with the weather. Phone inquiries are unavailable from December 28 to January 5 and resume on January 6.",
    },
    "jp": {
        "summary": "12月21日から冬季休業です（2027年2月14日まで）",
        "detail": "2026シーズンは12月20日まで営業し、12月21日から冬季休業に入ります。2027年2月14日まで休業し、天候により日程が変わる場合があります。電話でのお問い合わせは12月28日から1月5日まで受け付けず、1月6日から可能です。",
    },
}
ALERT_0445_RAW = "라비에벨 올드코스 동계휴장 2026.12.21(월)~2027.2.14(일) / 유선 문의 미운영 2026.12.28(월)~2027.1.5(화), 1월 6일(수)부터 가능 / 기후에 따라 일정은 다소 변경될 수 있습니다"


def lang_briefing(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("briefing", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})


def lang_fee(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("fee", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {})


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 관측최저가 정정
    for cid, (wd, we) in MARKET_FIX.items():
        m = courses[cid]["fee"]["market"]
        ow, oe = m.get("weekday_min"), m.get("weekend_min")
        if (ow, oe) != (wd, we):
            m["weekday_min"], m["weekend_min"] = wd, we
            log.append(f"{cid[-4:]} market {ow}/{oe} → {wd}/{we}")

    # 2) 9홀 단품 기준 note
    for cid in NOTE_9HOLE_COURSES:
        c = courses[cid]
        for lang in (None, "en", "jp"):
            key = lang or "ko"
            fee = lang_fee(c, lang)
            mk = fee.setdefault("market", {})
            if mk.get("note") != NOTE_9HOLE_SINGLE[key]:
                mk["note"] = NOTE_9HOLE_SINGLE[key]
                log.append(f"{cid[-4:]} note 9홀 기준({key})")

    # 3) 0445 라비에벨 동계휴장 정정
    c = courses["kr-golf-0445"]
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        b = lang_briefing(c, lang)
        a = b.setdefault("alert", {})
        a["summary"] = ALERT_0445[key]["summary"]
        a["detail"] = ALERT_0445[key]["detail"]
        if lang is None:
            a["period"] = {"from": "2026-12-21", "to": "2027-02-14", "reopen": "2027-02-15"}
            a["checked_at"] = "2026-12-20"
            a["raw"] = ALERT_0445_RAW
            a["source_file"] = "공식 공지 '동계 기간 휴장 안내' 이미지(2026.10.22 등록, 이미지 2026.12.14 갱신)"
    log.append("0445 라비에벨 동계휴장 12/21~2/14로 정정 · 알림 상세 원문 문구 복원(KO/EN/JP)")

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
