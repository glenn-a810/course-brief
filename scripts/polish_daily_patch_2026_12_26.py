#!/usr/bin/env python3
"""2026-12-26 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0003 광주CC — `briefing.notices.url`이 상세 뷰(event_view.asp?b_idx=382)로
       잡혀 있어 12/18 '2027년 1월 그린피 안내'(b_idx=383)가 스캔에서 빠졌었다.
       → 목록 URL `https://kjcc.co.kr/html/board/event_list.asp` 로 변경(200 확인).
  2) kr-golf-0262 센테리움CC — alert(동계휴장)와 중복되는 휴장 기간·운영 문구를
       recent_notice_text에서 빼고, 다른 공지(1~2월 그린피·패키지) 안내만 남김(KO/EN/JP).
  3) kr-golf-0224 기흥CC — alert(1/11 휴장)와 중복되는 '2027년 1월 11일(월)은 휴장해요'
       문장을 recent_notice_text에서 제거(KO/EN/JP).
  4) kr-golf-0137 한림안성 — 07:42 골프덕 재확인(매물 11건): 12/27·12/29 35,000원 매물
       생존 → 값 35,000/35,000 유지, note에 07:42 재확인 기록(KO/EN/JP).

    python3 scripts/polish_daily_patch_2026_12_26.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTICE_URL_0003 = "https://kjcc.co.kr/html/board/event_list.asp"

RECENT_0262 = {
    "ko": ("센테리움CC 동계휴장 안내를 올렸어요\n"
           "• 1~2월 그린피 안내와 1~2월 패키지 안내도 함께 올라와 있어요"),
    "en": ("Centerium CC has posted its winter closure notice\n"
           "• The January–February green fee and package notices are still up too"),
    "jp": ("センリウムCCが冬季休業のお知らせを掲載しました\n"
           "• 1〜2月のグリーンフィー案内とパッケージ案内もあわせてご確認ください"),
}

RECENT_0224 = {
    "ko": ("1/1(금) 비회원 그린피 할인 요금 안내를 새로 게시했어요\n"
           "• 2027년 1월 1일(금) 9:52~12:15 티오프는 10만 원이에요\n"
           "• 12월 비회원 그린피 할인 일정도 안내했어요 — 12월 25일 13만 원, 26~27일 11만 원, 28~31일 10만 원이에요"),
    "en": ("A non-member green fee discount notice for Friday 1 January has been posted\n"
           "• Tee times from 9:52 to 12:15 on 2027.01.01 are 100,000 won\n"
           "• December non-member green fee discounts are posted — 12/25 is 130,000 won, 12/26–27 is 110,000 won and 12/28–31 is 100,000 won"),
    "jp": ("1/1（金）非会員グリーンフィー割引料金のご案内を新たに掲載しました\n"
           "• 2027年1月1日（金）9:52〜12:15のティータイムは10万ウォンです\n"
           "• 12月の非会員グリーンフィー割引日程も案内しています — 12月25日は13万ウォン、26〜27日は11万ウォン、28〜31日は10万ウォンです"),
}

NOTE_0137 = {
    "ko": ("골프덕에 올라온 9홀 양도 티 가운데 가장 싼 1인 그린피예요. "
           "2026.12.26 05:13 기준 '지금 살 수 있는 매물' 23건에서 2026.12.26 토요일 40,000원, 2026.12.27 일요일 35,000원, "
           "2026.12.29 화요일·30 수요일·31 목요일 35,000원이 확인됐고, 07:42 재확인 때 11건 가운데 "
           "2026.12.27 일요일과 2026.12.29 화요일 35,000원 매물이 남아 있어 평일·주말 모두 35,000원이에요. "
           "양도 매물은 수시로 사라질 수 있어요. "
           "같은 기간 티픽 등급 기준 참고가는 97,000원이라 9홀 단품 양도 매물 기준을 유지해요."),
    "en": ("The lowest per-person green fee among nine-hole resale listings posted on Golfduck. "
           "As of 05:13 on 2026.12.26, 23 live listings included 40,000 won for Saturday 2026.12.26, 35,000 won for Sunday 2026.12.27 "
           "and 35,000 won for Tuesday 2026.12.29, Wednesday 2026.12.30 and Thursday 2026.12.31; when checked again at 07:42, "
           "listings for Sunday 2026.12.27 and Tuesday 2026.12.29 at 35,000 won were still there among 11 live listings, "
           "so the weekday and weekend lows are both 35,000 won. Resale listings can disappear at any time. "
           "Teepick's grade-based reference price is 97,000 won, so the single nine-hole resale listing basis is retained."),
    "jp": ("ゴルフダックに掲載された9ホール譲渡ティーのうち最も安い1人グリーンフィーです。"
           "2026.12.26 05:13時点で「今購入できる物件」23件のうち、2026.12.26土曜40,000ウォン、2026.12.27日曜35,000ウォン、"
           "2026.12.29火曜・30水曜・31木曜35,000ウォンが確認され、07:42の再確認でも11件の物件のうち"
           "2026.12.27日曜と2026.12.29火曜の35,000ウォンの物件が残っていたため、平日・週末とも35,000ウォンです。"
           "譲渡物件は随時消えることがあります。"
           "同じ期間のティーピックのグレード基準参考価格は97,000ウォンですので、9ホール単品の譲渡物件基準を維持します。"),
}


def lang_brief(c: dict, lang: str | None) -> dict:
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

    # 1) 0003 notices.url → 목록
    c = courses["kr-golf-0003"]
    notices = c["briefing"].setdefault("notices", {})
    if notices.get("url") != NOTICE_URL_0003:
        log.append(f"0003 notices.url {notices.get('url')} → {NOTICE_URL_0003}")
        notices["url"] = NOTICE_URL_0003

    # 2) 0262 recent_notice_text 중복 제거
    c = courses["kr-golf-0262"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0262[key]:
            b["recent_notice_text"] = RECENT_0262[key]
            log.append(f"0262 recent_notice_text({key}) 중복 정리")

    # 3) 0224 recent_notice_text 중복 제거
    c = courses["kr-golf-0224"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0224[key]:
            b["recent_notice_text"] = RECENT_0224[key]
            log.append(f"0224 recent_notice_text({key}) 중복 정리")

    # 4) 0137 note 07:42 재확인 기록
    c = courses["kr-golf-0137"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        mk = lang_fee(c, lang).setdefault("market", {})
        if mk.get("note") != NOTE_0137[key]:
            mk["note"] = NOTE_0137[key]
            log.append(f"0137 note({key}) 07:42 재확인")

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
