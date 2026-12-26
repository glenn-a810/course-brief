#!/usr/bin/env python3
"""2026-12-27 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0011 나주힐스CC — 수집(05:26) 뒤 공식 게시판에 12/27(일) 제설작업
       임시휴장 공지(no.3733, 2026.12.27)가 새로 올라왔다.
       → notices.items·휴장 태그에 추가, recent_notice_text(KO/EN/JP)를 오늘 휴장
         기준으로 갱신, 오늘 하루 closure alert 신규(재개장일 문구 없음 → reopen 없음).
  2) kr-golf-0393 샤인빌파크CC — 주말 129,000원은 1차 출처(인원 슬롯 API 12/27·1/2·1/3·
       1/9 + 인원 페이지 날짜표) 어디에도 없고 최저가가 130,000원(1/2·1/3 티업엔조이,
       1/1·1/2·1/3 페이지 표 130,000원). 네이버 예약은 이 구장·날짜를 받지 않음
       ('예약 안 받음'). → 주말 129,000 → 130,000원.
  3) kr-golf-0137 한림안성 — 골프덕 07:52 KST 재확인: 12/30·31과 1/2·1/3에 45,000원
       매물이 그대로 남아 있음(평일·주말 최저 45,000원 유지). note에 재확인 기록
       추가(KO/EN/JP).

    python3 scripts/polish_daily_patch_2026_12_27.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTICE_0011 = {
    "title": "12월 27일 일요일 임시휴장 안내!",
    "date": "2026-12-27",
    "url": "https://najuhills.com/board/notice/3733/",
}

RECENT_0011 = {
    "ko": ("최근 공지로 이런 내용이 올라와 있어요.\n"
           "• 12월 27일(일)은 제설작업으로 인해 임시휴장해요\n"
           "• 12월 26일(토)도 제설작업으로 인해 임시휴장했어요\n"
           "• 2027년 1월은 주중 그린피를 1만 원, 주말·공휴일 그린피를 2만 원 할인해 카트비 포함 4인 기준 주중 60,000원, 주말·공휴일 80,000원이에요\n"
           "• 12월 14일부터 적용되는 그린피 할인 안내가 올라왔어요\n"
           "• 2026~2027 동절기 단부제 알림이 있어요"),
    "en": ("Recent notices include:\n"
           "• The course is temporarily closed on Sunday 27 December for snow removal\n"
           "• The course was also temporarily closed on Saturday 26 December for snow removal\n"
           "• In January 2027 weekday green fees are cut by KRW 10,000 and weekend and holiday green fees by KRW 20,000, so a four-player round is KRW 60,000 on weekdays and KRW 80,000 on weekends and holidays including the cart fee\n"
           "• Green fee discount guidance applies from 14 December\n"
           "• A notice covers the 2026–2027 winter single-round schedule"),
    "jp": ("最近のお知らせにこんな内容が掲載されています。\n"
           "• 12月27日（日）は除雪作業のため臨時休業です\n"
           "• 12月26日（土）も除雪作業のため臨時休業しました\n"
           "• 2027年1月は平日グリーンフィーを1万ウォン、週末・祝日を2万ウォン割引し、カート代込み4人基準で平日60,000ウォン、週末・祝日80,000ウォンです\n"
           "• 12月14日からのグリーンフィー割引案内があります\n"
           "• 2026〜2027冬季単部制のお知らせがあります"),
}

ALERT_0011 = {
    "type": "closure",
    "level": "caution",
    "confirmed": True,
    "summary": "12월 27일(일)은 제설작업으로 임시휴장해요",
    "detail": ("12월 27일(일)은 제설작업으로 인해 임시휴장해요\n"
               "• 12월 26일(토)에 이어 27일(일)도 임시휴장해요"),
    "period": {"from": "2026-12-27", "to": "2026-12-27"},
    "checked_at": "2026-12-27",
    "source_url": "https://najuhills.com/board/notice/3733/",
    "source_file": "공식 공지사항(12월 27일 일요일 임시휴장 안내, 2026.12.27)",
}

ALERT_0011_I18N = {
    "en": {
        "summary": "Temporarily closed on Sunday 27 December for snow removal",
        "detail": ("The course is temporarily closed on Sunday 27 December for snow removal\n"
                   "• Along with Saturday 26 December, Sunday 27 December is also a temporary closure"),
    },
    "jp": {
        "summary": "12月27日（日）は除雪作業のため臨時休業です",
        "detail": ("12月27日（日）は除雪作業のため臨時休業です\n"
                   "• 12月26日（土）に続き、27日（日）も臨時休業です"),
    },
}

REPLACE_0137 = {
    "ko": ("양도 매물은 수시로 사라질 수 있어요.",
           "07:52 재확인 때도 2026.12.30 수요일·31 목요일과 2027.01.02 토요일·03 일요일에 45,000원 매물이 남아 있었어요. "
           "양도 매물은 수시로 사라질 수 있어요."),
    "en": ("Resale listings can disappear at any time.",
           "When checked again at 07:52, 45,000 won listings were still there for Wednesday 2026.12.30, Thursday 2026.12.31, "
           "Saturday 2027.01.02 and Sunday 2027.01.03. Resale listings can disappear at any time."),
    "jp": ("譲渡物件は随時消えることがあります。",
           "07:52の再確認でも、2026.12.30水曜・31木曜と2027.01.02土曜・03日曜に45,000ウォンの物件が残っていました。"
           "譲渡物件は随時消えることがあります。"),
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

    # 1) 0011 나주힐스 — 12/27 임시휴장 공지·alert
    c = courses["kr-golf-0011"]
    n = c["briefing"].setdefault("notices", {})
    items = n.setdefault("items", [])
    if not items or items[0].get("url") != NOTICE_0011["url"]:
        items.insert(0, dict(NOTICE_0011))
        log.append("0011 notices.items[0] 12/27 임시휴장 공지 추가")
    tags = n.setdefault("tags", {})
    hold = tags.setdefault("휴장", [])
    if not hold or hold[0].get("url") != NOTICE_0011["url"]:
        hold.insert(0, dict(NOTICE_0011))
        log.append("0011 notices.tags.휴장[0] 추가")
    for lang, title in (("en", "Temporary closure on Sunday 27 December"),
                        ("jp", "12月27日 臨時休業のご案内")):
        en_items = lang_brief(c, lang).setdefault("notices", {}).setdefault("items", [])
        if not en_items or en_items[0].get("date") != "2026-12-27":
            en_items.insert(0, {"title": title, "date": "2026-12-27"})
            log.append(f"0011 notices.items[0]({lang}) 12/27 임시휴장 공지 추가")
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0011[key]:
            b["recent_notice_text"] = RECENT_0011[key]
            log.append(f"0011 recent_notice_text({key}) 12/27 휴장 반영")
    if lang_brief(c, None).get("alert") != ALERT_0011:
        lang_brief(c, None)["alert"] = dict(ALERT_0011)
        log.append("0011 alert 신규(2026-12-27 closure)")
    for lang in ("en", "jp"):
        a = lang_brief(c, lang).setdefault("alert", {})
        for k, v in ALERT_0011_I18N[lang].items():
            if a.get(k) != v:
                a[k] = v
                log.append(f"0011 alert({lang}) {k}")

    # 2) 0393 샤인빌파크CC — 주말 129,000 → 130,000
    c = courses["kr-golf-0393"]
    mk = c["fee"]["market"]
    if mk.get("weekend_min") == 129000:
        mk["weekend_min"] = 130000
        log.append("0393 weekend_min 129000 → 130000")

    # 3) 0137 한림안성 — 07:52 재확인 기록
    c = courses["kr-golf-0137"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        mk = lang_fee(c, lang).setdefault("market", {})
        note = mk.get("note") or ""
        old_s, new_s = REPLACE_0137[key]
        if old_s in note and new_s not in note:
            mk["note"] = note.replace(old_s, new_s)
            log.append(f"0137 note({key}) 07:52 재확인 추가")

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
