#!/usr/bin/env python3
"""2026-12-28 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0011 나주힐스CC — 수집(05:26) 뒤 공식 게시판에 12/28(월) 제설작업
       임시휴장 공지(no.3734, 2026.12.28)가 새로 올라왔다.
       "오늘 12월 28일 월요일은 제설작업으로 인하여 임시 휴장합니다."
       → notices.items·휴장 태그에 추가, recent_notice_text(KO/EN/JP)를 오늘 휴장
         기준으로 갱신, 12/28 하루 closure alert로 교체(원문에 재개장일 문구 없음 → reopen 없음).
  2) kr-golf-0001 인서울27 · kr-golf-0421 블랙밸리 — 만료 alert 해제
       (apply_daily_patch merge()가 null을 무시해 패치로는 지워지지 않음).
       0001: 12/27 하루 휴장 종료·게시판 새 글 없음(최신 idx=241).
       0421: 적설 휴장 12/21~12/27 종료·연장 공지 없음(게시판 API 상위 10건 동일),
             12/28 티스캐너 90,000원 36건 예약 가능.
  3) kr-golf-0494 OKCC — alert(1/1 하루 휴장)와 중복되는 recent_notice_text의
       휴장 문장을 빼고 겨울 특별할인 이벤트 안내만 남김(KO/EN/JP).
  4) kr-golf-0222 힐마루 — 티픽 헤더 '주말 13.1만 최저·12/27 관측'은 창(12/28~1/10)
       밖 관측값이고, 오늘 예약 타이밍 지도의 순수 주말(1/2·1/3) 최저는 140,000원
       → 주말 131,000 → 140,000원 (같은 회차 0230·0263의 지도·날짜표 기준과 일치).
  5) kr-golf-0137 한림안성 — 골프덕 07:50 KST 재확인: '지금 살 수 있는 매물' 21건
       (3시간 내 확인)에 12/30·31·1/2·1/3 45,000원 매물이 다시 올라와 있음
       (05:17엔 50,000/80,000). → 주중 50,000 → 45,000 · 주말 80,000 → 45,000,
       note(KO/EN/JP)를 07:50 재확인 기준으로 갱신.

    python3 scripts/polish_daily_patch_2026_12_28.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

EXPIRE_ALERTS = ["kr-golf-0001", "kr-golf-0421"]

NOTICE_0011 = {
    "title": "12월 28일 월요일 임시 휴장 안내!",
    "date": "2026-12-28",
    "url": "https://najuhills.com/board/notice/3734/",
}

RECENT_0011 = {
    "ko": ("최근 공지로 이런 내용이 올라와 있어요.\n"
           "• 12월 28일(월)은 제설작업으로 인해 임시휴장해요\n"
           "• 12월 27일(일)은 제설작업으로 인해 임시휴장했어요\n"
           "• 12월 26일(토)도 제설작업으로 인해 임시휴장했어요\n"
           "• 2027년 1월은 주중 그린피를 1만 원, 주말·공휴일 그린피를 2만 원 할인해 카트비 포함 4인 기준 주중 60,000원, 주말·공휴일 80,000원이에요\n"
           "• 12월 14일부터 적용되는 그린피 할인 안내가 올라왔어요\n"
           "• 2026~2027 동절기 단부제 알림이 있어요"),
    "en": ("Recent notices include:\n"
           "• The course is temporarily closed on Monday 28 December for snow removal\n"
           "• The course was temporarily closed on Sunday 27 December for snow removal\n"
           "• The course was also temporarily closed on Saturday 26 December for snow removal\n"
           "• In January 2027 weekday green fees are cut by KRW 10,000 and weekend and holiday green fees by KRW 20,000, so a four-player round is KRW 60,000 on weekdays and KRW 80,000 on weekends and holidays including the cart fee\n"
           "• Green fee discount guidance applies from 14 December\n"
           "• A notice covers the 2026–2027 winter single-round schedule"),
    "jp": ("最近のお知らせにこんな内容が掲載されています。\n"
           "• 12月28日（月）は除雪作業のため臨時休業です\n"
           "• 12月27日（日）は除雪作業のため臨時休業しました\n"
           "• 12月26日（土）も除雪作業のため臨時休業しました\n"
           "• 2027年1月は平日グリーンフィーを1万ウォン、週末・祝日を2万ウォン割引し、カート代込み4人基準で平日60,000ウォン、週末・祝日80,000ウォンです\n"
           "• 12月14日からのグリーンフィー割引案内があります\n"
           "• 2026〜2027冬季単部制のお知らせがあります"),
}

ALERT_0011 = {
    "type": "closure",
    "level": "caution",
    "confirmed": True,
    "summary": "12월 28일(월)은 제설작업으로 임시휴장해요",
    "detail": ("12월 28일(월)은 제설작업으로 인해 임시휴장해요\n"
               "• 12월 26일(토)·27일(일)에 이어 28일(월)도 임시휴장해요"),
    "period": {"from": "2026-12-28", "to": "2026-12-28"},
    "checked_at": "2026-12-28",
    "source_url": "https://najuhills.com/board/notice/3734/",
    "source_file": "공식 공지사항(12월 28일 월요일 임시 휴장 안내, 2026.12.28)",
}

ALERT_0011_I18N = {
    "en": {
        "summary": "Temporarily closed on Monday 28 December for snow removal",
        "detail": ("The course is temporarily closed on Monday 28 December for snow removal\n"
                   "• After Saturday 26 and Sunday 27 December, Monday 28 December is also a temporary closure"),
    },
    "jp": {
        "summary": "12月28日（月）は除雪作業のため臨時休業です",
        "detail": ("12月28日（月）は除雪作業のため臨時休業です\n"
                   "• 12月26日（土）・27日（日）に続き、28日（月）も臨時休業です"),
    },
}

RECENT_0494 = {
    "ko": ("2027년 1월 1일 임시휴장 안내가 새로 올라왔어요\n"
           "• 겨울 특별할인 이벤트도 진행 중이에요 — 18홀 4인 기준 그린피가 평일 50,000원, 주말·공휴일 80,000원이고 카트비는 팀당 80,000원이에요"),
    "en": ("A notice on the temporary closure for 2027.01.01 has been posted\n"
           "• A winter special discount event is also running — the 18-hole, four-player green fee is KRW 50,000 on weekdays and KRW 80,000 on weekends and holidays, with a cart fee of KRW 80,000 per team"),
    "jp": ("2027年1月1日の臨時休場のお知らせが新しく掲載されました\n"
           "• 冬季特別割引イベントも実施中です — 18ホール4人プレーのグリーンフィーは平日50,000ウォン、土日祝80,000ウォン、カート代は1チーム80,000ウォンです"),
}

NOTE_0137 = {
    "ko": ("골프덕에 올라온 9홀 양도 티 가운데 가장 싼 1인 그린피예요. "
           "2026.12.28 07:50 기준 '지금 살 수 있는 매물' 21건(3시간 내 확인된 매물)은 "
           "2026.12.30 수요일·31 목요일과 2027.01.02 토요일·03 일요일에 45,000원, "
           "2027.01.04 월요일·05 화요일에 50,000원이에요. "
           "날짜별 최저가는 2026.12.28 월요일 65,000원, 2026.12.29 화요일 70,000원, "
           "2026.12.30 수요일·31 목요일·2027.01.01 금요일·02 토요일·03 일요일 45,000원, "
           "2027.01.04 월요일·05 화요일 50,000원, 2027.01.08 금요일 100,000원이에요. "
           "평일 최저는 2026.12.30 수요일·31 목요일 45,000원, 주말 최저는 2027.01.02 토요일·03 일요일 45,000원이에요. "
           "양도 매물은 수시로 사라질 수 있어요. "
           "같은 기간 티픽 등급 기준 참고가는 97,000원이라 9홀 단품 양도 매물 기준을 유지해요."),
    "en": ("The lowest per-person green fee among nine-hole resale tickets posted on Golfduck. "
           "As of 07:50 on 2026.12.28, the 21 listings in 'available now' (confirmed within the last three hours) "
           "are 45,000 won for Wednesday 2026.12.30, Thursday 2026.12.31, Saturday 2027.01.02 and Sunday 2027.01.03, "
           "and 50,000 won for Monday 2027.01.04 and Tuesday 2027.01.05. "
           "The daily lowest prices are 65,000 won for Monday 2026.12.28, 70,000 won for Tuesday 2026.12.29, "
           "45,000 won for Wednesday 2026.12.30, Thursday 2026.12.31, Friday 2027.01.01, Saturday 2027.01.02 and Sunday 2027.01.03, "
           "50,000 won for Monday 2027.01.04 and Tuesday 2027.01.05, and 100,000 won for Friday 2027.01.08. "
           "The weekday low is 45,000 won on Wednesday 2026.12.30 and Thursday 2026.12.31, "
           "and the weekend low is 45,000 won on Saturday 2027.01.02 and Sunday 2027.01.03. "
           "Resale listings can disappear at any time. "
           "Teepick's grade-based reference price for the same period is 97,000 won, so the single nine-hole resale listing basis is retained."),
    "jp": ("ゴルフダックに掲載された9ホール譲渡ティーのうち最も安い1人グリーンフィーです。"
           "2026.12.28 07:50時点の「今購入できる物件」21件（3時間以内に確認された物件）は、"
           "2026.12.30水曜・31木曜と2027.01.02土曜・03日曜の45,000ウォン、2027.01.04月曜・05火曜の50,000ウォンです。"
           "日別の最安値は、2026.12.28月曜65,000ウォン、2026.12.29火曜70,000ウォン、"
           "2026.12.30水曜・31木曜・2027.01.01金曜・02土曜・03日曜45,000ウォン、"
           "2027.01.04月曜・05火曜50,000ウォン、2027.01.08金曜100,000ウォンです。"
           "平日の最安値は2026.12.30水曜・31木曜の45,000ウォン、週末の最安値は2027.01.02土曜・03日曜の45,000ウォンです。"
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

    # 1) 0011 나주힐스 — 12/28 임시휴장 공지·alert
    c = courses["kr-golf-0011"]
    n = c["briefing"].setdefault("notices", {})
    items = n.setdefault("items", [])
    if not items or items[0].get("url") != NOTICE_0011["url"]:
        items.insert(0, dict(NOTICE_0011))
        log.append("0011 notices.items[0] 12/28 임시휴장 공지 추가")
    tags = n.setdefault("tags", {})
    hold = tags.setdefault("휴장", [])
    if not hold or hold[0].get("url") != NOTICE_0011["url"]:
        hold.insert(0, dict(NOTICE_0011))
        log.append("0011 notices.tags.휴장[0] 추가")
    for lang, title in (("en", "Temporary closure on Monday 28 December"),
                        ("jp", "12月28日 臨時休業のご案内")):
        en_items = lang_brief(c, lang).setdefault("notices", {}).setdefault("items", [])
        if not en_items or en_items[0].get("date") != "2026-12-28":
            en_items.insert(0, {"title": title, "date": "2026-12-28"})
            log.append(f"0011 notices.items[0]({lang}) 12/28 임시휴장 공지 추가")
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0011[key]:
            b["recent_notice_text"] = RECENT_0011[key]
            log.append(f"0011 recent_notice_text({key}) 12/28 휴장 반영")
    b = lang_brief(c, None)
    if b.get("alert") != ALERT_0011:
        b["alert"] = dict(ALERT_0011)
        log.append("0011 alert 교체(2026-12-28 closure)")
    for lang in ("en", "jp"):
        a = lang_brief(c, lang).setdefault("alert", {})
        for k, v in ALERT_0011_I18N[lang].items():
            if a.get(k) != v:
                a[k] = v
                log.append(f"0011 alert({lang}) {k}")

    # 2) 만료 alert 정리 (0001·0421)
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

    # 3) 0494 OKCC recent_notice_text alert 중복 정리
    c = courses["kr-golf-0494"]
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(c, lang)
        if b.get("recent_notice_text") != RECENT_0494[key]:
            b["recent_notice_text"] = RECENT_0494[key]
            log.append(f"0494 recent_notice_text({key}) 휴장 문장 정리")

    # 4) 0222 힐마루 주말 131,000 → 140,000
    c = courses["kr-golf-0222"]
    mk = c["fee"]["market"]
    if mk.get("weekend_min") == 131000:
        mk["weekend_min"] = 140000
        log.append("0222 weekend_min 131000 → 140000")

    # 5) 0137 한림안성 07:50 재확인 — 45,000/45,000 + note
    c = courses["kr-golf-0137"]
    mk = c["fee"]["market"]
    if mk.get("weekday_min") != 45000:
        log.append(f"0137 weekday {mk.get('weekday_min')} → 45000")
        mk["weekday_min"] = 45000
    if mk.get("weekend_min") != 45000:
        log.append(f"0137 weekend {mk.get('weekend_min')} → 45000")
        mk["weekend_min"] = 45000
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        m = lang_fee(c, lang).setdefault("market", {})
        if m.get("note") != NOTE_0137[key]:
            m["note"] = NOTE_0137[key]
            log.append(f"0137 note({key}) 07:50 재확인 기준 갱신")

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
