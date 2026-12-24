#!/usr/bin/env python3
"""2026-12-25 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구·알림 정정.

  1) kr-golf-0504 태인CC — 예약처(네이버 예약) 재조회 성공(07:45 KST):
       1/2~3 80,000원 · 1/4~7 60,000원 (4인·18홀, 12/26~27 140,000 · 12/28~31 110,000)
       → 주중 70,000 → 60,000 · 주말 110,000 → 80,000 및 note 갱신(KO/EN/JP).
       공식 1월 이벤트 공지(카트 포함)는 평일 80,000·주말 100,000이고 예약처 표시가는 20,000 낮다.
  2) kr-golf-0355 김해정산 — 1/2(토) 09:23 티스캐너 170,000원(4인 18홀)이 열려
       주말 250,000 → 170,000 (전일 값 복귀, 14일 창 최저).
  3) kr-golf-0310·0421·0449 + 신규 0164·0183 — 공지 원문에 없는 추정 reopen 삭제
       (apply_daily_patch merge()가 null을 무시해 패치로는 지워지지 않음).
  4) 만료된 alert 정리 — 0002(12/13 대회)·0059(12/21 휴장)·0131(12/10~13 2부제)·
       0290(12/6~13 공사)·0299(12/23 휴장) → briefing.alert = null, i18n alert 삭제.
  5) kr-golf-0032·0103·0120·0127 — 티픽 최저가는 양도·할인 티 기준이고 조인 매물은
       넣지 않음(0120 페이지: 조인 1인 6만원~ 별도 표시 vs 헤더 최저 9만) → note 문구 정정.
  6) kr-golf-0137 한림안성 — 08:00 골프덕 재확인 17건, 12/26 40,000 · 12/27·29·30 35,000 생존 → note에 기록.

    python3 scripts/polish_daily_patch_2026_12_25.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTE_0504 = {
    "ko": ("공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. 시간대에 따라 달라질 수 있어요. "
           "14일 기준으로 2027.01.04~2027.01.07 평일 티타임이 60,000원, 2027.01.02~2027.01.03 주말 티타임이 80,000원이에요. "
           "2026.12.26~2026.12.27 주말 티타임은 140,000원, 2026.12.28~2026.12.31 평일 티타임은 110,000원이에요. "
           "공식 공지의 1월 이벤트 그린피(카트 포함)는 평일 80,000원, 주말 100,000원이에요."),
    "en": ("The lowest per-person green fee among 4-player, 18-hole tee times listed on public booking channels. "
           "Prices can vary by time of day. Over the 14-day window, weekday tee times from 2027.01.04 to 2027.01.07 are KRW 60,000 "
           "and weekend tee times on 2027.01.02–2027.01.03 are KRW 80,000. Weekend tee times on 2026.12.26–2026.12.27 are KRW 140,000, "
           "and weekday tee times on 2026.12.28–2026.12.31 are KRW 110,000. "
           "The official January event green fee (cart included) is KRW 80,000 on weekdays and KRW 100,000 on weekends."),
    "jp": ("公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。時間帯によって変わることがあります。"
           "14日間の基準では、2027.01.04〜2027.01.07の平日ティータイムが60,000ウォン、2027.01.02〜2027.01.03の週末ティータイムが80,000ウォンです。"
           "2026.12.26〜2026.12.27の週末ティータイムは140,000ウォン、2026.12.28〜2026.12.31の平日ティータイムは110,000ウォンです。"
           "公式お知らせの1月イベントグリーンフィー（カート込み）は平日80,000ウォン、週末100,000ウォンです。"),
}

NOTE_0137 = {
    "ko": ("골프덕에 올라온 9홀 양도 티 가운데 가장 싼 1인 그린피예요. "
           "2026.12.25 05:16 기준 '지금 살 수 있는 매물' 9건에서 2026.12.26 토요일 40,000원, 2026.12.27 일요일 35,000원, "
           "2026.12.30 수요일 35,000원이 확인됐고, 08:00 재확인 시에도 매물 17건 가운데 같은 날짜 매물이 남아 있어 "
           "평일·주말 모두 35,000원이에요. 양도 매물은 수시로 사라질 수 있어요. "
           "같은 기간 티픽 등급 기준 참고가는 97,000원이라 9홀 단품 양도 매물 기준을 유지해요."),
    "en": ("The lowest per-person green fee among nine-hole resale listings posted on Golfduck. "
           "As of 05:16 on 2026.12.25, 9 live listings included 40,000 won for Saturday 2026.12.26, 35,000 won for Sunday 2026.12.27 "
           "and 35,000 won for Wednesday 2026.12.30; when checked again at 08:00, listings for the same dates were still there among 17 live listings, "
           "so the weekday and weekend lows are both 35,000 won. Resale listings can disappear at any time. "
           "Teepick's grade-based reference price is 97,000 won, so the single nine-hole resale listing basis is retained."),
    "jp": ("ゴルフダックに掲載された9ホール譲渡ティーのうち最も安い1人グリーンフィーです。"
           "2026.12.25 05:16時点で「今購入できる物件」9件のうち、2026.12.26土曜40,000ウォン、2026.12.27日曜35,000ウォン、"
           "2026.12.30水曜35,000ウォンが確認され、08:00の再確認でも17件の物件のうち同じ日付の物件が残っていたため、"
           "平日・週末とも35,000ウォンです。譲渡物件は随時消えることがあります。"
           "同じ期間のティーピックのグレード基準参考価格は97,000ウォンですので、9ホール単品の譲渡物件基準を維持します。"),
}

TEEPICK_FIX = {
    "ko": [
        ("양도·할인 티와 조인 매물까지 넣어 본 값이라 정상 예약가와 다를 수 있어요.",
         "양도·할인 티 기준으로 본 값이고 조인 매물은 넣지 않았어요. 정상 예약가와 다를 수 있어요."),
        ("양도·할인 티와 조인 매물까지 넣어 본 값이에요.",
         "양도·할인 티 기준으로 본 값이고 조인 매물은 넣지 않았어요."),
    ],
    "en": [
        ("It also counts resale and discount tickets and join listings, so it can differ from the standard booking rate.",
         "It counts resale and discount tickets only, not join listings, so it can differ from the standard booking rate."),
        ("It also counts resale and discount tickets and join listings.",
         "It counts resale and discount tickets only, not join listings."),
    ],
    "jp": [
        ("譲渡・割引チケットやジョイン募集まで含めた値のため、通常の予約価格と異なる場合があります。",
         "譲渡・割引チケットのみを対象とし、ジョイン募集は含めていないため、通常の予約価格と異なる場合があります。"),
        ("譲渡・割引チケットやジョイン募集まで含めた値です。",
         "譲渡・割引チケットのみを対象とし、ジョイン募集は含めていません。"),
    ],
}

DROP_REOPEN = ["kr-golf-0310", "kr-golf-0421", "kr-golf-0449", "kr-golf-0164", "kr-golf-0183"]
EXPIRE_ALERTS = ["kr-golf-0002", "kr-golf-0059", "kr-golf-0131", "kr-golf-0290", "kr-golf-0299"]
TEEPICK_WORDING = ["kr-golf-0032", "kr-golf-0103", "kr-golf-0120", "kr-golf-0127"]


def lang_fee(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("fee", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {})


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0504 60,000 / 80,000 + note
    c = courses["kr-golf-0504"]
    m = c["fee"]["market"]
    if m.get("weekday_min") != 60000:
        log.append(f"0504 weekday {m.get('weekday_min')} → 60000")
        m["weekday_min"] = 60000
    if m.get("weekend_min") != 80000:
        log.append(f"0504 weekend {m.get('weekend_min')} → 80000")
        m["weekend_min"] = 80000
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        mk = lang_fee(c, lang).setdefault("market", {})
        if mk.get("note") != NOTE_0504[key]:
            mk["note"] = NOTE_0504[key]
            log.append(f"0504 note({key})")

    # 2) 0355 weekend 170,000
    m = courses["kr-golf-0355"]["fee"]["market"]
    if m.get("weekend_min") != 170000:
        log.append(f"0355 weekend {m.get('weekend_min')} → 170000")
        m["weekend_min"] = 170000

    # 3) 추정 reopen 삭제
    for k in DROP_REOPEN:
        a = courses[k]["briefing"].get("alert")
        if isinstance(a, dict):
            p = a.get("period")
            if isinstance(p, dict) and "reopen" in p:
                log.append(f"{k} alert period.reopen {p.get('reopen')} 삭제")
                del p["reopen"]

    # 4) 만료 alert 정리
    for k in EXPIRE_ALERTS:
        c = courses[k]
        a = c["briefing"].get("alert")
        if isinstance(a, dict):
            log.append(f"{k} 만료 alert 정리 ({a.get('summary')})")
            c["briefing"]["alert"] = None
        for lang in ("en", "jp"):
            br = c.get("i18n", {}).get(lang, {}).get("briefing")
            if isinstance(br, dict) and "alert" in br:
                del br["alert"]
                log.append(f"{k} i18n {lang} alert 삭제")

    # 5) 티픽 '조인 매물 포함' 문구 정정
    for k in TEEPICK_WORDING:
        c = courses[k]
        for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
            mk = lang_fee(c, lang).setdefault("market", {})
            note = mk.get("note") or ""
            new = note
            for old, rep in TEEPICK_FIX[key]:
                if old in new:
                    new = new.replace(old, rep)
            if new != note:
                mk["note"] = new
                log.append(f"{k} note({key}) 조인 문구 정정")

    # 6) 0137 note
    c = courses["kr-golf-0137"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        mk = lang_fee(c, lang).setdefault("market", {})
        if mk.get("note") != NOTE_0137[key]:
            mk["note"] = NOTE_0137[key]
            log.append(f"0137 note({key})")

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
