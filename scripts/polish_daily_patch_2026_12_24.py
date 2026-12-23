#!/usr/bin/env python3
"""2026-12-24 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  1) kr-golf-0288 마론컨트리클럽 — 주중 105,000 → 55,000 · 주말 140,000 → 60,000
        패치(05:19 수집)는 티업엔조이 특가가 스냅샷에서 빠져 105,000/140,000 으로
        올렸으나, 07:39 인원(k389) 슬롯 API 재조회에서 티업엔조이 `꼭!꼭! 4인`
        선결제(팀당 40,000원) 티가 다시 잡혔다: 12/24·28~31 55,000원,
        12/26 60,000원(12/27 70,000원). 12-16~12-21 검수 기준(예약 탭 4인 최저,
        티업엔조이 선결제 포함)대로 55,000/60,000 유지.

  2) kr-golf-0036 JNJ골프리조트 — 주중 66,000 → 67,500
        전일 값 66,000원은 2026.12.23 티였고 오늘 14일 창(12/24~1/6)에서 빠졌다.
        인원(k361) 페이지 4인·18홀 날짜표와 슬롯 API 모두 12/31 09:36 티스캐너
        특가 67,500원이 창 내 주중 최저다(12/30 76,500 · 1/4 75,000). 주말
        99,000원(12/27)은 그대로.

  3) kr-golf-0421 블랙밸리컨트리클럽 — 2027년 1월 이용요금 공지(10557) 원문 확인:
        `2027년 1월 1일(금) 신정 당일 휴장`, `2인 내장 시 카트료 50% 할인
        (45,000원/팀)` 이 빠져 있어 recent_notice_text·fee.basis 에 추가(KO/EN/JP).

  4) kr-golf-0137 한림안성 — 골프덕 재확인(07:40): 05:12 기준 13건(12/26 40,000 ·
        12/27 35,000 · 12/29·30 35,000)이 그대로 남아 있음을 note 에 기록(KO/EN/JP).

    python3 scripts/polish_daily_patch_2026_12_24.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTE_0137 = {
    "ko": ("골프덕에 올라온 9홀 양도 티 가운데 가장 싼 1인 그린피예요. "
           "2026.12.24 05:12 기준 '지금 살 수 있는 매물' 13건에서 2026.12.26 토요일 40,000원, 2026.12.27 일요일 35,000원, "
           "2026.12.29 화요일 35,000원, 2026.12.30 수요일 35,000원이 확인됐고, 07:40 재확인 시에도 같은 매물이 남아 있어 "
           "평일·주말 모두 35,000원이에요. 양도 매물은 수시로 사라질 수 있어요. "
           "같은 기간 티픽 등급 기준 참고가는 97,000원이라 9홀 단품 양도 매물 기준을 유지해요."),
    "en": ("The lowest per-person green fee among nine-hole resale listings posted on Golfduck. "
           "As of 05:12 on 2026.12.24, 13 live listings included 40,000 won for Saturday 2026.12.26, "
           "35,000 won for Sunday 2026.12.27, and 35,000 won for Tuesday 2026.12.29 and Wednesday 2026.12.30; "
           "the same listings were still there when checked again at 07:40, so the weekday and weekend lows are both 35,000 won. "
           "Resale listings can disappear at any time. Teepick's grade-based reference price is 97,000 won, "
           "so the single nine-hole resale listing basis is retained."),
    "jp": ("ゴルフダックに掲載された9ホール譲渡ティーのうち最も安い1人グリーンフィーです。"
           "2026.12.24 05:12時点で「今購入できる物件」13件のうち、2026.12.26土曜40,000ウォン、2026.12.27日曜35,000ウォン、"
           "2026.12.29火曜35,000ウォン、2026.12.30水曜35,000ウォンが確認され、07:40の再確認でも同じ物件が残っていたため、"
           "平日・週末とも35,000ウォンです。譲渡物件は随時消えることがあります。"
           "同じ期間のティーピックのグレード基準参考価格は97,000ウォンですので、9ホール単品の譲渡物件基準を維持します。"),
}

RECENT_0421 = {
    "ko": ("2027년 1월 이용요금 안내가 새로 올라왔어요\n"
           "• 1월 그린피는 주중 50,000원, 주말 80,000원이에요(1인·18홀, 단부제 09:20~12:08)\n"
           "• 카트료는 대당 90,000원, 캐디피는 팀당 150,000원이에요\n"
           "• 1월에는 지역할인이 적용되지 않고, 3팀(10명) 이상 내장하면 1인, 5팀(16명) 이상 내장하면 2인 그린피가 면제돼요\n"
           "• 2027년 1월 1일(금) 신정 당일은 휴장해요\n"
           "• 2인만 내장하면 카트료가 50% 할인돼요(45,000원/팀)\n"
           "• 적설로 인한 임시 휴장 안내도 올라와 있어요"),
    "en": ("The January 2027 usage fee notice is newly posted\n"
           "• January green fees are KRW 50,000 on weekdays and KRW 80,000 on weekends (per person, 18 holes, single session, 09:20–12:08)\n"
           "• Cart fee is KRW 90,000 per cart and caddie fee is KRW 150,000 per team\n"
           "• Local resident discounts do not apply in January, and groups of 3 teams (10 players) or more get one green fee waived while 5 teams (16 players) or more get two waived\n"
           "• The course is closed on New Year's Day, Friday, January 1, 2027\n"
           "• When only two players share a cart, the cart fee is 50% off (KRW 45,000 per team)\n"
           "• A temporary closure notice due to snow is also posted"),
    "jp": ("2027年1月の利用料金案内が新しく掲載されました\n"
           "• 1月のグリーンフィーは平日50,000ウォン、週末80,000ウォンです（1人・18ホール、単部制 09:20〜12:08）\n"
           "• カート料金は1台90,000ウォン、キャディーフィーは1チーム150,000ウォンです\n"
           "• 1月は地域割引が適用されず、3チーム（10名）以上の内蔵で1名、5チーム（16名）以上の内蔵で2名のグリーンフィーが免除されます\n"
           "• 2027年1月1日（金）元日は休場します\n"
           "• 2名のみの内蔵だとカート料金が50%割引（45,000ウォン/チーム）になります\n"
           "• 積雪による臨時休場のお知らせも掲載されています"),
}

BASIS_0421 = {
    "ko": ("1인·18홀, 2027년 1월 이용요금 공지(단부제 09:20~12:08)\n"
           "• 1월 그린피는 주중 50,000원, 주말 80,000원이에요\n"
           "• 카트료는 대당 90,000원, 캐디피는 팀당 150,000원이에요\n"
           "• 1월에는 지역할인이 적용되지 않아요\n"
           "• 3팀(10명) 이상 내장 시 1인, 5팀(16명) 이상 내장 시 2인 그린피가 면제돼요\n"
           "• 2027년 1월 1일(금) 신정 당일은 휴장해요\n"
           "• 2인 내장 시 카트료는 50% 할인(45,000원/팀)돼요"),
    "en": ("Per person, 18 holes, per the January 2027 usage fee notice (single session, 09:20–12:08)\n"
           "• January green fees are KRW 50,000 on weekdays and KRW 80,000 on weekends\n"
           "• Cart fee is KRW 90,000 per cart and caddie fee is KRW 150,000 per team\n"
           "• Local resident discounts do not apply in January\n"
           "• Groups of 3 teams (10 players) or more get one green fee waived, and 5 teams (16 players) or more get two waived\n"
           "• The course is closed on New Year's Day, Friday, January 1, 2027\n"
           "• When two players share a cart, the cart fee is 50% off (KRW 45,000 per team)"),
    "jp": ("1人・18ホール、2027年1月の利用料金案内による（単部制 09:20〜12:08）\n"
           "• 1月のグリーンフィーは平日50,000ウォン、週末80,000ウォンです\n"
           "• カート料金は1台90,000ウォン、キャディーフィーは1チーム150,000ウォンです\n"
           "• 1月は地域割引が適用されません\n"
           "• 3チーム（10名）以上の内蔵で1名、5チーム（16名）以上の内蔵で2名のグリーンフィーが免除されます\n"
           "• 2027年1月1日（金）元日は休場します\n"
           "• 2名でカートに同乗する場合、カート料金は50%割引（45,000ウォン/チーム）です"),
}


def lang_fee(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("fee", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {})


def lang_brief(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("briefing", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0288 55,000 / 60,000
    m = courses["kr-golf-0288"]["fee"]["market"]
    if m.get("weekday_min") != 55000:
        log.append(f"0288 weekday {m.get('weekday_min')} → 55000")
        m["weekday_min"] = 55000
    if m.get("weekend_min") != 60000:
        log.append(f"0288 weekend {m.get('weekend_min')} → 60000")
        m["weekend_min"] = 60000

    # 2) 0036 67,500
    m = courses["kr-golf-0036"]["fee"]["market"]
    if m.get("weekday_min") != 67500:
        log.append(f"0036 weekday {m.get('weekday_min')} → 67500")
        m["weekday_min"] = 67500

    # 3) 0421 recent_notice_text · basis (KO/EN/JP)
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        b = lang_brief(courses["kr-golf-0421"], lang)
        if b.get("recent_notice_text") != RECENT_0421[key]:
            b["recent_notice_text"] = RECENT_0421[key]
            log.append(f"0421 recent_notice_text({key})")
        f = lang_fee(courses["kr-golf-0421"], lang)
        if f.get("basis") != BASIS_0421[key]:
            f["basis"] = BASIS_0421[key]
            log.append(f"0421 basis({key})")

    # 4) 0137 note (KO/EN/JP)
    for lang, key in ((None, "ko"), ("en", "en"), ("jp", "jp")):
        mk = lang_fee(courses["kr-golf-0137"], lang).setdefault("market", {})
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
