#!/usr/bin/env python3
"""2026-12-29 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0011 나주힐스CC — 12/28 하루 제설 임시휴장 alert 만료 해제.
       07:5x KST 재확인까지 공식 공지 게시판 최신 글은 no.3734(12/28 임시휴장)이고
       12/29 당일 휴장·연장·재개 공지가 없음 → briefing.alert = None 및
       i18n.en/jp.briefing.alert 키 삭제(apply_daily_patch merge()가 null을 무시해
       패치로는 지워지지 않음).
       recent_notice_text 의 12/28 휴장 불릿도 지난 일이 되어 과거형으로 맞춤(KO/EN/JP).
  2) kr-golf-0180 은화삼컨트리클럽 — 신규 공지 '2027년 주말예약 접수 안내'(2026-12-28)
       i18n.en/jp 공지 항목에 date 키가 빠져 있어 KO와 맞춰 date 를 채움.
       본문 이미지 확인: 결과 통보는 접수 8~10일 뒤 10:00(4/6→4/14, 7/6→7/14, 9/7→9/15
       는 8일)이라 '10일 뒤' 문구를 '8~10일 뒤'로 정확히 고침(KO/EN/JP).

    python3 scripts/polish_daily_patch_2026_12_29.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

RECENT_0011 = {
    "ko": ("최근 공지로 이런 내용이 올라와 있어요.\n"
           "• 12월 28일(월)은 제설작업으로 인해 임시휴장했어요\n"
           "• 12월 27일(일)은 제설작업으로 인해 임시휴장했어요\n"
           "• 12월 26일(토)도 제설작업으로 인해 임시휴장했어요\n"
           "• 2027년 1월은 주중 그린피를 1만 원, 주말·공휴일 그린피를 2만 원 할인해 4인 내장 시 카트비 포함 1인당 주중 60,000원, 주말·공휴일 80,000원이에요\n"
           "• 12월 14일부터 적용되는 그린피 할인 안내가 올라왔어요\n"
           "• 2026~2027 동절기 단부제 알림이 있어요"),
    "en": ("Recent notices include:\n"
           "• The course was temporarily closed on Monday 28 December for snow removal\n"
           "• The course was temporarily closed on Sunday 27 December for snow removal\n"
           "• The course was also temporarily closed on Saturday 26 December for snow removal\n"
           "• In January 2027 weekday green fees are cut by KRW 10,000 and weekend and holiday green fees by KRW 20,000, so the per-player rate including the cart fee is KRW 60,000 on weekdays and KRW 80,000 on weekends and holidays for a four-player group\n"
           "• Green fee discount guidance applies from 14 December\n"
           "• A notice covers the 2026–2027 winter single-round schedule"),
    "jp": ("最近のお知らせにこんな内容が掲載されています。\n"
           "• 12月28日（月）は除雪作業のため臨時休業しました\n"
           "• 12月27日（日）は除雪作業のため臨時休業しました\n"
           "• 12月26日（土）も除雪作業のため臨時休業しました\n"
           "• 2027年1月は平日グリーンフィーを1万ウォン、週末・祝日を2万ウォン割引し、4名入場時のカート代込み1人あたり料金は平日60,000ウォン、週末・祝日80,000ウォンです\n"
           "• 12月14日からのグリーンフィー割引案内があります\n"
           "• 2026〜2027冬季単部制のお知らせがあります"),
}

RECENT_0180_OLD_NEW = {
    "ko": ("예약은 홈페이지와 앱의 예약하기-주말예약접수에서 접수하고, 3월 이후 일정도 매달 첫 화요일에 접수해 결과는 10일 뒤 10:00에 알려줘요",
           "예약은 홈페이지와 앱의 예약하기-주말예약접수에서 접수하고, 3월 이후 일정도 매달 첫 화요일에 접수해 결과는 8~10일 뒤 10:00에 알려줘요"),
    "en": ("schedules from March onward are also accepted on the first Tuesday of each month with results announced at 10:00 ten days later",
           "schedules from March onward are also accepted on the first Tuesday of each month with results announced at 10:00 eight to ten days later"),
    "jp": ("3月以降の日程も毎月第一火曜日に受け付けて結果は10日後の10:00にお知らせします",
           "3月以降の日程も毎月第一火曜日に受け付けて結果は8〜10日後の10:00にお知らせします"),
}


def lang_brief(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("briefing", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0011 나주힐스 — 만료 alert 해제 + recent 과거형 정리
    c = courses["kr-golf-0011"]
    if isinstance(c["briefing"].get("alert"), dict):
        log.append(f"0011 만료 alert 해제 ({c['briefing']['alert'].get('summary')})")
        c["briefing"]["alert"] = None
    for lang in ("en", "jp"):
        br = c.get("i18n", {}).get(lang, {}).get("briefing")
        if isinstance(br, dict) and "alert" in br:
            del br["alert"]
            log.append(f"0011 i18n {lang} alert 삭제")
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0011[key]:
            b["recent_notice_text"] = RECENT_0011[key]
            log.append(f"0011 recent_notice_text({key}) 12/28 휴장 과거형 정리")

    # 2) 0180 은화삼 — i18n 공지 date 키 보완, 결과 통보 주기 문구 정정
    c = courses["kr-golf-0180"]
    for lang, title in (("en", "2027 weekend reservation schedule notice"),
                        ("jp", "2027年 週末予約受付案内")):
        items = lang_brief(c, lang).setdefault("notices", {}).setdefault("items", [])
        if items and "date" not in items[0]:
            items[0]["date"] = "2026-12-28"
            log.append(f"0180 i18n {lang} notices.items[0].date 보완")
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        txt = b.get("recent_notice_text") or ""
        old, new = RECENT_0180_OLD_NEW[key]
        if old in txt:
            b["recent_notice_text"] = txt.replace(old, new, 1)
            log.append(f"0180 recent_notice_text({key}) 결과 통보 8~10일 뒤로 정정")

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
