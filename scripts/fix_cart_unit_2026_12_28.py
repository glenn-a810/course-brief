#!/usr/bin/env python3
"""2026-12-28 카트비 청구 단위(1인당/팀당/그린피 포함/미확인) 정리 + 요금 단위 번역 수정.

이슈 1 — kr-golf-0011(나주힐스CC) 1월 요금 안내의 "4인 기준" 문구가 4인 전체 금액처럼
  읽혀 EN/JP 번역까지 팀 금액으로 오해되던 문제. 공식 공지 3730은 "4인 내장시 카트비
  포함 60,000원 (1인 요금)"이다. 같은 유형("4인 기준"만 적고 1인당임을 밝히지 않은
  그린피 안내)을 전수 확인해 함께 수정한다.
  · kr-golf-0011 (fee.note, recent_notice_text) — 공지 3730·3729 기준 1인당
  · kr-golf-0005 (fee.note, recent_notice_text) — 공식 요금표(카트료 포함 1인 입장요금) 기준
  · kr-golf-0486 (weekday_text·weekend_text·recent_notice_text) — 공식 요금표 18홀 그린피
  · kr-golf-0494 (recent_notice_text) — 공식 기준요금표(4인 내장시 카트비 포함/1인당) 기준
  · kr-golf-0030 (weekday_text·weekend_text) — fee.note의 "4인 기준 1인 그린피"
  · kr-golf-0263 (recent_notice_text) — 회원 요금표 본인 1인 기준
  · kr-golf-0436 (weekday_text) — 공식 요금표 1인 요금 범위
  그리고 EN/JP 번역에서 단위가 빠진 항목(kr-golf-0010·0041 EN, kr-golf-0377 EN/JP,
  카트료 EN "/unit" 5곳)을 보강한다.

이슈 2 — 카트비를 1인당/per_person · 팀당/per_team · 그린피 포함/included ·
  미확인/unknown 으로 구분해 `fee.cart.unit`에 명시한다.
  · 기본: 요금표·예약처가 팀당(4인 1대)으로 적은 카트비 → per_team
  · 공식 요금 원문·공지가 1인당으로 확인된 구장 → per_person
  · 그린피에 포함된 구장 → included (계산기가 카트비를 두 번 더하지 않는다)
  · 금액·단위를 확인하지 못한 구장 → unknown (합계에서 빼고 화면에 밝힌다)

  python3 scripts/fix_cart_unit_2026_12_28.py [--apply]   # --apply 없으면 미리보기
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

UNITS = ("per_person", "per_team", "included", "unknown")

# 공식 요금표·공지·공개 요금표에서 "1인당"으로 확인된 카트비
PER_PERSON = {
    "kr-golf-0011": "나주힐스 공식 이용요금·요금표: 카트비 1인 15,000, 1팀 1대 60,000",
    "kr-golf-0041": "오시아노 공개 예약처: 카트비 30,000원(인당)",
    "kr-golf-0060": "냉천 공식 공지: 1인 카트비 9홀 10,000원/인 (18홀 20,000)",
    "kr-golf-0062": "강화웰빙: 1인용 배터리 카트, 1인당 8,000원",
    "kr-golf-0069": "송도골프클럽 요금: 카트비 8,000원은 8홀 1인 기준",
    "kr-golf-0076": "대덕복지센터: AI카트 9,000원 / 개인(수동)카트 2,000원 — 1인 이용 카트",
    "kr-golf-0081": "삼남골프장: 카트비는 1인 20,000원(9홀 10,000원) — 값 미기재",
    "kr-golf-0095": "1·2·3 골프장 요금표: 카트비 (6홀 1인) 2,000원",
    "kr-golf-0101": "일산스프링힐스 공식 요금표: 카트피 1인당 10,000원(9홀)·20,000원(18홀)",
    "kr-golf-0182": "지산퍼블릭: 1인용 전동카트 8,000원(수동카트 무료)",
    "kr-golf-0218": "포천아도니스 대중: 카트요금 10,000원 (1인, 9홀), 1인 1카트 의무",
    "kr-golf-0243": "에콜리안제천 공식 이용안내: 전동카트 5,000원/인·수동카트 2,000원/인(9홀)",
    "kr-golf-0459": "용평리조트대중골프장: 모노카트(셀프) 1인 8,000원",
}

# 그린피에 카트비가 포함된 구장 (계산기·목록·비교에서 카트비를 따로 더하지 않는다)
INCLUDED = {
    "kr-golf-0005": "옥과기안 공식 요금표: 18홀 셀프 90,000·9홀 50,000 '카트료 포함'",
    "kr-golf-0016": "창평 공식 12월 요금안내: 팀당 60,000원이 그린피에 포함",
    "kr-golf-0018": "클린밸리 공식 11~12월 안내: 카트피 팀당 100,000 포함 (그린피·기본요금·카트비 포함)",
    "kr-golf-0034": "백양우리 공식 요금표: 카트비 그린피에 포함",
    "kr-golf-0270": "계룡산: 전동카트 이용(그린피에 포함)",
    "kr-golf-0486": "아네스빌 공식 요금표: 그린피는 카트비 포함(전동카트 80,000/팀 별도 부과 없음)",
}

# 카트 필드는 있지만 금액·단위를 확인하지 못한 구장
UNKNOWN = {
    "kr-golf-0074": "클럽72(하늘): 카트 금액·단위 미확인",
    "kr-golf-0126": "마에스트로: 카트 금액·단위 미확인",
    "kr-golf-0365": "삼삼: 공식 자료에 카트 요금 없음",
    "kr-golf-0400": "꿈드림목장: 영업 중단으로 요금 없음",
    "kr-golf-0479": "웰리힐리퍼블릭: 공식 요금표 미게시",
    "kr-golf-0496": "상떼힐: 카트 금액·단위 미확인",
    "kr-golf-0512": "골드힐: 미개장",
}

# (course_id, path, old, new) — KO/EN/JP 문구 수정
TEXT_FIXES = [
    # kr-golf-0011 나주힐스 — 공지 3730 "4인 내장시 카트비 포함 60,000원 (1인 요금)"
    ("kr-golf-0011", ("fee", "note"),
     "12월 14일~31일은 동절기 1만원 할인으로 4인 기준 카트비 포함 주중 60,000원, 주말·공휴일 90,000원이에요.",
     "12월 14일~31일은 동절기 1만원 할인으로 4인 내장 시 카트비 포함 1인당 주중 60,000원, 주말·공휴일 90,000원이에요."),
    ("kr-golf-0011", ("i18n", "en", "fee", "note"),
     "From 14 to 31 December a KRW 10,000 winter discount brings it to KRW 60,000 on weekdays and KRW 90,000 at weekends and on public holidays for a four-player group with the cart included.",
     "From 14 to 31 December a KRW 10,000 winter discount brings the per-player rate with the cart included to KRW 60,000 on weekdays and KRW 90,000 at weekends and on public holidays for a four-player group."),
    ("kr-golf-0011", ("i18n", "jp", "fee", "note"),
     "12月14日〜31日は冬季1万ウォン割引で、4名の場合カート代込みで平日60,000ウォン、週末・祝日90,000ウォンです。",
     "12月14日〜31日は冬季1万ウォン割引で、4名の場合カート代込みの1人あたり料金が平日60,000ウォン、週末・祝日90,000ウォンです。"),
    ("kr-golf-0011", ("briefing", "recent_notice_text"),
     "카트비 포함 4인 기준 주중 60,000원, 주말·공휴일 80,000원이에요",
     "4인 내장 시 카트비 포함 1인당 주중 60,000원, 주말·공휴일 80,000원이에요"),
    ("kr-golf-0011", ("i18n", "en", "briefing", "recent_notice_text"),
     "so a four-player round is KRW 60,000 on weekdays and KRW 80,000 on weekends and holidays including the cart fee",
     "so the per-player rate including the cart fee is KRW 60,000 on weekdays and KRW 80,000 on weekends and holidays for a four-player group"),
    ("kr-golf-0011", ("i18n", "jp", "briefing", "recent_notice_text"),
     "カート代込み4人基準で平日60,000ウォン、週末・祝日80,000ウォンです",
     "4名入場時のカート代込み1人あたり料金は平日60,000ウォン、週末・祝日80,000ウォンです"),
    # kr-golf-0005 옥과기안 — 공식 요금표 18홀 셀프 90,000(카트료 포함) 1인 입장요금
    ("kr-golf-0005", ("fee", "note"),
     "4인 기준 카트비가 포함된 금액이고",
     "4인 내장 시 1인당 요금에 카트비가 포함된 금액이고"),
    ("kr-golf-0005", ("i18n", "en", "fee", "note"),
     "The price is for four players and includes the cart fee, and refunds are calculated on the regular rate.",
     "The price is per player for a four-player group and includes the cart fee, and refunds are calculated on the regular rate."),
    ("kr-golf-0005", ("i18n", "jp", "fee", "note"),
     "4名基準でカート代込みの金額で、払い戻しは通常料金を基準に適用します。",
     "4名入場時の1人あたり料金でカート代込みの金額です。払い戻しは通常料金を基準に適用します。"),
    ("kr-golf-0005", ("briefing", "recent_notice_text"),
     "18홀 주중 60,000원, 주말·공휴일 90,000원이에요(4인 기준, 카트비 포함)",
     "18홀 주중 60,000원, 주말·공휴일 90,000원이에요(4인 내장 시 1인당, 카트비 포함)"),
    ("kr-golf-0005", ("i18n", "en", "briefing", "recent_notice_text"),
     "(four players, cart fee included)",
     "(per player for four players, cart fee included)"),
    ("kr-golf-0005", ("i18n", "jp", "briefing", "recent_notice_text"),
     "（4名基準、カート代込み）",
     "（4名入場時の1人あたり、カート代込み）"),
    # kr-golf-0486 아네스빌 — 공식 요금표 18홀 그린피(카트비 포함) 1인 기준
    ("kr-golf-0486", ("fee", "weekday_text"),
     "70,000원 (12월 14~31일, 단부제, 4인 기준, 18홀, 카트비 포함)",
     "70,000원 (12월 14~31일, 단부제, 18홀, 4인 내장 시 1인당, 카트비 포함)"),
    ("kr-golf-0486", ("i18n", "en", "fee", "weekday_text"),
     "KRW 70,000 (14–31 December, single session, four players, 18 holes, cart fee included)",
     "KRW 70,000 (14–31 December, single session, 18 holes, per player for four players, cart fee included)"),
    ("kr-golf-0486", ("i18n", "jp", "fee", "weekday_text"),
     "70,000ウォン（12月14〜31日、単部制、4人基準、18ホール、カート料金込）",
     "70,000ウォン（12月14〜31日、単部制、18ホール、4名入場時の1人あたり、カート料金込）"),
    ("kr-golf-0486", ("fee", "weekend_text"),
     "100,000원 (12월 14~31일, 단부제, 4인 기준, 18홀, 카트비 포함)",
     "100,000원 (12월 14~31일, 단부제, 18홀, 4인 내장 시 1인당, 카트비 포함)"),
    ("kr-golf-0486", ("i18n", "en", "fee", "weekend_text"),
     "KRW 100,000 (14–31 December, single session, four players, 18 holes, cart fee included)",
     "KRW 100,000 (14–31 December, single session, 18 holes, per player for four players, cart fee included)"),
    ("kr-golf-0486", ("i18n", "jp", "fee", "weekend_text"),
     "100,000ウォン（12月14〜31日、単部制、4人基準、18ホール、カート料金込）",
     "100,000ウォン（12月14〜31日、単部制、18ホール、4名入場時の1人あたり、カート料金込）"),
    ("kr-golf-0486", ("briefing", "recent_notice_text"),
     "주중 70,000원, 주말 100,000원이에요(4인 기준, 카트비 포함)",
     "주중 70,000원, 주말 100,000원이에요(4인 내장 시 1인당, 카트비 포함)"),
    ("kr-golf-0486", ("i18n", "en", "briefing", "recent_notice_text"),
     "single session all day (four players, cart fee included)",
     "single session all day (per player for four players, cart fee included)"),
    ("kr-golf-0486", ("i18n", "jp", "briefing", "recent_notice_text"),
     "平日70,000ウォン・週末100,000ウォンです（4人基準、カート料金込）",
     "平日70,000ウォン・週末100,000ウォンです（4名入場時の1人あたり、カート料金込）"),
    # kr-golf-0494 OKCC — 공식 기준요금표 "4인 내장시 이용요금(카트비 포함/1인당)"
    ("kr-golf-0494", ("briefing", "recent_notice_text"),
     "18홀 4인 기준 그린피가 평일 50,000원, 주말·공휴일 80,000원이고",
     "18홀 4인 내장 시 1인당 그린피가 평일 50,000원, 주말·공휴일 80,000원이고"),
    ("kr-golf-0494", ("i18n", "en", "briefing", "recent_notice_text"),
     "the 18-hole, four-player green fee is KRW 50,000 on weekdays and KRW 80,000 on weekends and holidays",
     "the 18-hole green fee is KRW 50,000 per player on weekdays and KRW 80,000 per player on weekends and holidays for a four-player group"),
    ("kr-golf-0494", ("i18n", "jp", "briefing", "recent_notice_text"),
     "18ホール4人プレーのグリーンフィーは平日50,000ウォン、土日祝80,000ウォン",
     "18ホール4名入場時の1人あたりグリーンフィーは平日50,000ウォン、土日祝80,000ウォン"),
    # kr-golf-0030 웨스트오션 — fee.note "18홀 4인 기준 1인 그린피"
    ("kr-golf-0030", ("fee", "weekday_text"),
     "105,000원(3~4인, 월~금)",
     "105,000원(3~4인 기준 1인당, 월~금)"),
    ("kr-golf-0030", ("i18n", "en", "fee", "weekday_text"),
     "KRW 105,000 (3–4 players, Monday–Friday)",
     "KRW 105,000 per player (3–4 players, Monday–Friday)"),
    ("kr-golf-0030", ("i18n", "jp", "fee", "weekday_text"),
     "105,000ウォン（3〜4名、月〜金）",
     "105,000ウォン（3〜4名の場合1人あたり、月〜金）"),
    ("kr-golf-0030", ("fee", "weekend_text"),
     "145,000원(3~4인, 토·일·공휴일)",
     "145,000원(3~4인 기준 1인당, 토·일·공휴일)"),
    ("kr-golf-0030", ("i18n", "en", "fee", "weekend_text"),
     "KRW 145,000 (3–4 players, Saturdays, Sundays and holidays)",
     "KRW 145,000 per player (3–4 players, Saturdays, Sundays and holidays)"),
    ("kr-golf-0030", ("i18n", "jp", "fee", "weekend_text"),
     "145,000ウォン（3〜4名、土・日・祝日）",
     "145,000ウォン（3〜4名の場合1人あたり、土・日・祝日）"),
    # kr-golf-0263 스타cc — 회원 요금표 본인 1인 기준
    ("kr-golf-0263", ("briefing", "recent_notice_text"),
     "평일 6만 원, 주말 7만 원이에요(4인)",
     "평일 6만 원, 주말 7만 원이에요(4인 기준 1인당)"),
    ("kr-golf-0263", ("i18n", "en", "briefing", "recent_notice_text"),
     "for January self-play rounds (four players)",
     "for January self-play rounds (per player for four players)"),
    ("kr-golf-0263", ("i18n", "jp", "briefing", "recent_notice_text"),
     "週末7万ウォンです（4名）",
     "週末7万ウォンです（4名基準・1人あたり）"),
    # kr-golf-0436 월송리 — 공식 요금표 1인 요금 범위
    ("kr-golf-0436", ("fee", "weekday_text"),
     "주중 99,000~160,000원(3~4인 기준)",
     "주중 1인당 99,000~160,000원(3~4인 기준)"),
    ("kr-golf-0436", ("i18n", "en", "fee", "weekday_text"),
     "Weekdays 99,000 to 160,000 won (based on 3 to 4 people)",
     "Weekdays 99,000 to 160,000 won per player (based on 3 to 4 people)"),
    ("kr-golf-0436", ("i18n", "jp", "fee", "weekday_text"),
     "平日99,000～160,000ウォン(3～4人基準)",
     "平日1人あたり99,000～160,000ウォン(3～4人基準)"),
    # EN/JP 번역에서 빠진 단위 보강
    ("kr-golf-0010", ("i18n", "en", "fee", "note"),
     "Green fee for nine holes with the cart fee included.",
     "Green fee per player for nine holes with the cart fee included."),
    ("kr-golf-0041", ("i18n", "en", "fee", "note"),
     "so the green fee is for 18 holes played as two loops of nine:",
     "so the green fee per player is for 18 holes played as two loops of nine:"),
    ("kr-golf-0377", ("i18n", "en", "fee", "caddie", "text"),
     "KRW 140,000",
     "KRW 140,000 per team"),
    ("kr-golf-0377", ("i18n", "jp", "fee", "caddie", "text"),
     "140,000ウォン",
     "140,000ウォン／組"),
    ("kr-golf-0428", ("i18n", "en", "fee", "cart", "text"), "100,000 won/unit", "100,000 won/cart"),
    ("kr-golf-0438", ("i18n", "en", "fee", "cart", "text"), "100,000 won/unit", "100,000 won/cart"),
    ("kr-golf-0440", ("i18n", "en", "fee", "cart", "text"), "100,000 won/unit", "100,000 won/cart"),
    ("kr-golf-0472", ("i18n", "en", "fee", "cart", "text"), "100,000 won/unit", "100,000 won/cart"),
    ("kr-golf-0478", ("i18n", "en", "fee", "cart", "text"), "100,000 won/unit", "100,000 won/cart"),
]


def get_path(obj, path):
    cur = obj
    for key in path:
        cur = cur[key]
    return cur


def set_path(obj, path, value):
    cur = obj
    for key in path[:-1]:
        cur = cur[key]
    cur[path[-1]] = value


def classify_all(doc) -> dict[str, list[str]]:
    """모든 구장의 fee.cart.unit을 결정해 반환 (변경은 하지 않음)."""
    out: dict[str, list[str]] = {u: [] for u in UNITS}
    for c in doc["courses"]:
        cid = c["course_id"]
        fee = c.get("fee") or {}
        cart = fee.get("cart")
        if cart is None:
            out["unknown"].append(cid)
            continue
        if cid in PER_PERSON:
            out["per_person"].append(cid)
        elif cid in INCLUDED:
            out["included"].append(cid)
        elif cid in UNKNOWN:
            out["unknown"].append(cid)
        else:
            out["per_team"].append(cid)
    return out


def apply(doc) -> tuple[int, int]:
    units = classify_all(doc)
    by_id = {}
    for unit, ids in units.items():
        for cid in ids:
            by_id[cid] = unit
    changed_unit = 0
    for c in doc["courses"]:
        fee = c.get("fee") or {}
        cart = fee.get("cart")
        if cart is None:
            continue
        want = by_id[c["course_id"]]
        if cart.get("unit") != want:
            cart["unit"] = want
            changed_unit += 1
    changed_text = 0
    for cid, path, old, new in TEXT_FIXES:
        c = next(x for x in doc["courses"] if x["course_id"] == cid)
        try:
            cur = get_path(c, path)
        except (KeyError, TypeError) as exc:
            raise SystemExit(f"{cid} {'.'.join(path)} 경로 없음: {exc}")
        if cur == new:
            continue
        if old not in cur:
            raise SystemExit(f"{cid} {'.'.join(path)} 원문 불일치:\n  찾음: {old!r}\n  실제: {cur!r}")
        set_path(c, path, cur.replace(old, new, 1))
        changed_text += 1
    return changed_unit, changed_text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    with open(SOURCE, encoding="utf-8") as f:
        doc = json.load(f)
    units = classify_all(doc)
    print("카트비 단위 분류:", {k: len(v) for k, v in units.items()}, "합계", sum(len(v) for v in units.values()))
    if not args.apply:
        cur = {}
        for c in doc["courses"]:
            cart = (c.get("fee") or {}).get("cart")
            if cart is not None:
                cur[cart.get("unit")] = cur.get(cart.get("unit"), 0) + 1
        print("현재 fee.cart.unit:", cur)
        return 0
    cu, ct = apply(doc)
    with open(SOURCE, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"적용 완료 — unit {cu}곳, 문구 {ct}건 수정")
    return 0


if __name__ == "__main__":
    sys.exit(main())
