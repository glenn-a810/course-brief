#!/usr/bin/env python3
"""2026-12-31 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) kr-golf-0126 마에스트로 CC — 신규 동계휴장 alert(2027.01.01~01.29, 01.30 재개장)와
     recent_notice_text 가 같은 내용이라 중복 → recent_notice_text(KO/EN/JP)를 비움
     (전일 상태와 동일, 휴장 안내는 alert 로만 노출).
  2) kr-golf-0263 스타cc — 신규 동계휴장 alert(2026.12.26~2027.01.08)가 휴장안내 공지
     내용을 모두 담고 있어 recent_notice_text 가 alert 와 중복 → 전일 recent(동계이벤트 3)
     로 되돌림(KO/EN/JP).
  3) kr-golf-0348 거제뷰컨트리클럽 — alert 가 1월 운영·요금(공지 17339)으로 바뀐 뒤에도
     recent_notice_text 가 '12월 운영시간과 요금' 그대로여서 최신 공지(17340
     '2027년 1월 1일(금) 1부 내장객 전원 떡국 무료제공', 이미지 판독) 내용으로 교체(KO/EN/JP).
  4) kr-golf-0412 크라운CC — 카카오골프 '골프장에서 알립니다!' 원문의
     '▷ 2인·5인 이용 가능 시간 — 1부 첫 티오프~08:30 이전, 2부 12:30 이후' 조건이
     ops.five_player 에 빠져 있어 value·evidence(KO/EN/JP)와 recent_notice_text(KO/EN/JP)에 반영.

    python3 scripts/polish_daily_patch_2026_12_31.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

RECENT_0263 = {
    "ko": ("동계이벤트 3을 공지했어요\n"
           "• 2027년 1월 1일~31일 회원권 구매고객 대상으로 1월 셀프라운드 평일 6만 원, 주말 7만 원이에요(4인 기준 1인당)\n"
           "• 2027년 1월·2월 비회원 그린피는 주중 8만 8천 원, 토요일·일요일·공휴일 9만 8천 원이에요(셀프라운드)\n"
           "• 2월 7일은 휴장해요"),
    "en": ("Winter event 3 is posted\n"
           "• From 1 to 31 January 2027, membership holders pay 60,000 won on weekdays and 70,000 won on weekends for January self-play rounds (per player for four players)\n"
           "• January–February 2027 visitor green fees are 88,000 won on weekdays and 98,000 won on Saturdays, Sundays and holidays (self-play)\n"
           "• The course is closed on 7 February"),
    "jp": ("冬季イベント3を案内しました\n"
           "• 2027年1月1日～31日、会員券購入者向けに1月のセルフラウンドが平日6万ウォン、週末7万ウォンです（4名基準・1人あたり）\n"
           "• 2027年1月・2月のビジターグリーンフィーは平日88,000ウォン、土曜・日曜・祝日98,000ウォンです（セルフプレー）\n"
           "• 2月7日は休場です"),
}

RECENT_0348 = {
    "ko": "2027년 1월 1일(금) 1부 내장객 전원에게 떡국을 무료로 제공해요",
    "en": "Free rice-cake soup for all first-session players on Friday 1 January 2027",
    "jp": "2027年1月1日（金）1部の利用者全員に、餅入りスープ（トックク）を無料で提供します",
}

FIVE_0412 = {
    "ko": ("2027년 1월~2월에는 5인 플레이도 할 수 있어요(유선 예약만 가능, 2카트·2캐디 진행). "
           "1부(첫 티오프~08:30 이전)와 2부(12:30 이후) 시간대에 할 수 있어요"),
    "en": ("Five-player rounds are also available from January to February 2027 (phone booking only; two carts and two caddies), "
           "during the first session (up to 08:30) and the second session (from 12:30)"),
    "jp": ("2027年1月〜2月は5人プレーも可能です（電話予約のみ、カート2台・キャディ2名で進行）。"
           "1部（最初のティーオフ〜08:30以前）と2部（12:30以降）の時間帯に可能です"),
}
FIVE_EVIDENCE_0412 = "27년 1~2월 특별 프로모션 — 2인·5인 이용 가능 시간: 1부 첫 티오프~08:30 이전, 2부 12:30 이후"

RECENT_0412 = {
    "ko": ("2027년 1월~2월 새해 2인·5인 플레이 프로모션이 있어요\n"
           "• 2인 플레이 추가요금(1인당 주중 20,000원·주말 30,000원)이 1부(첫 티오프~08:30 이전)와 2부(12:30 이후)에는 면제돼요\n"
           "• 5인 플레이도 1부(첫 티오프~08:30 이전)와 2부(12:30 이후)에 할 수 있어요(유선 예약만 가능, 2카트·2캐디 진행)"),
    "en": ("There is a New Year two-player and five-player promotion for January–February 2027\n"
           "• The two-player surcharge (KRW 20,000 per person on weekdays, KRW 30,000 on weekends) is waived during the first session (up to 08:30) and the second session (from 12:30)\n"
           "• Five-player rounds are also available during the first session (up to 08:30) and the second session (from 12:30) (phone booking only; two carts and two caddies)"),
    "jp": ("2027年1月〜2月の新春2人・5人プレープロモーションがあります\n"
           "• 2人プレーの追加料金（1人あたり平日20,000ウォン・週末30,000ウォン）は1部（最初のティーオフ〜08:30以前）と2部（12:30以降）は無料です\n"
           "• 5人プレーも1部（最初のティーオフ〜08:30以前）と2部（12:30以降）に可能です（電話予約のみ、カート2台・キャディ2名で進行）"),
}


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0126 마에스트로 — alert 와 같은 recent_notice_text 제거
    c = courses["kr-golf-0126"]
    if c["briefing"].get("recent_notice_text") is not None:
        c["briefing"]["recent_notice_text"] = None
        log.append("0126 recent_notice_text(ko) 비움 — alert 중복")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        if ib.get("recent_notice_text") is not None:
            ib["recent_notice_text"] = None
            log.append(f"0126 recent_notice_text({lang}) 비움 — alert 중복")

    # 2) 0263 스타cc — alert 중복 recent 를 전일(동계이벤트 3)로 되돌림
    c = courses["kr-golf-0263"]
    if c["briefing"].get("recent_notice_text") != RECENT_0263["ko"]:
        c["briefing"]["recent_notice_text"] = RECENT_0263["ko"]
        log.append("0263 recent_notice_text(ko) → 동계이벤트 3 (alert 중복 제거)")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        if ib.get("recent_notice_text") != RECENT_0263[lang]:
            ib["recent_notice_text"] = RECENT_0263[lang]
            log.append(f"0263 recent_notice_text({lang}) → 동계이벤트 3")

    # 3) 0348 거제뷰 — 12월 문구 → 떡국 무료제공 공지
    c = courses["kr-golf-0348"]
    if c["briefing"].get("recent_notice_text") != RECENT_0348["ko"]:
        c["briefing"]["recent_notice_text"] = RECENT_0348["ko"]
        log.append("0348 recent_notice_text(ko) → 1/1 떡국 무료제공 공지")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        if ib.get("recent_notice_text") != RECENT_0348[lang]:
            ib["recent_notice_text"] = RECENT_0348[lang]
            log.append(f"0348 recent_notice_text({lang}) → 1/1 떡국 무료제공 공지")

    # 4) 0412 크라운CC — 5인 플레이 이용 시간(1부·2부) 반영
    c = courses["kr-golf-0412"]
    five = c["ops"]["five_player"]
    if five.get("value") != FIVE_0412["ko"]:
        five["value"] = FIVE_0412["ko"]
        log.append("0412 ops.five_player.value(ko) — 1부·2부 시간대 추가")
    if FIVE_EVIDENCE_0412 not in (five.get("evidence") or []):
        five.setdefault("evidence", []).append(FIVE_EVIDENCE_0412)
        log.append("0412 ops.five_player.evidence — 2인·5인 이용 가능 시간 추가")
    for lang in ("en", "jp"):
        op = c["i18n"][lang]["ops"]["five_player"]
        if op.get("value") != FIVE_0412[lang]:
            op["value"] = FIVE_0412[lang]
            log.append(f"0412 ops.five_player.value({lang}) — 1부·2부 시간대 추가")
    if c["briefing"].get("recent_notice_text") != RECENT_0412["ko"]:
        c["briefing"]["recent_notice_text"] = RECENT_0412["ko"]
        log.append("0412 recent_notice_text(ko) — 5인 플레이 시간대 추가")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        if ib.get("recent_notice_text") != RECENT_0412[lang]:
            ib["recent_notice_text"] = RECENT_0412[lang]
            log.append(f"0412 recent_notice_text({lang}) — 5인 플레이 시간대 추가")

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
