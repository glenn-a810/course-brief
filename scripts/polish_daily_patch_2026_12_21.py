#!/usr/bin/env python3
"""2026-12-21 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  1) kr-golf-0288 마론컨트리클럽 — 관측최저가 125,000/180,000 → 55,000/60,000
        패치가 인원(k389)의 골프존 티스캐너·네이버 정상 예약가(125,000/180,000)로
        올렸으나, 인원 '예약' 탭(양도 제외)의 4인 18홀 최저는 티업엔조이 4인 선결제 특가로
        12/22 60,000 · 12/23 60,000 · 12/24 55,000 · 12/26 60,000 · 12/27 70,000원이다.
        (양도 탭은 12/23 45,000원~ 등 별도). 12-16·12-18·12-19·12-20 검수와 같은 기준
        (공개 예약처 예약 탭 최저, 4인 18홀)으로 되돌린다.

  2) kr-golf-0227 링크나인골프클럽 — 주중 35,000 → 45,000 (9홀×2 4인 기준)
        패치 주중 35,000원은 인원 '2주 참고 최저가'(9홀·인원 조건 상관없이)의 값이다.
        실제 '날짜별 빈자리 4인 기준' 표의 주중 최저는 12/28(월) 45,000원이고, 이는
        '9홀×2 최저가 · 카카오골프 선결제 (4인필수) 카카오골프특가' 4인 18홀(9홀×2)
        티타임이다. note(9홀×2(18홀) 4인 기준)와 값의 기준을 맞춘다.

  3) kr-golf-0196 사우스스프링스C.C — recent_notice_text 중복 제거 (KO/EN/JP)
        동절기 휴장(2026.12.21~2027.01.28)은 alert 카드가 이미 기간과 함께 보여 준다.
        recent_notice_text 가 같은 휴장 기간을 한 번 더 말하고 있어, 실제로 함께 게시된
        '동계 단부제 운영안내'(2026-12-01, 공지 394: 2026.12.7~2027.2.21 단부제 운영)로
        바꾼다. (공지 원문 이미지 확인)

  4) kr-golf-0227 링크나인 — 새 공지 '2027년 1월 그린피 안내' URL을 상세 보기로
        목록 페이지(company04.asp?b_idx=428)로는 글이 열리지 않아
        company04_view.asp?b_idx=428 상세 URL로 바꾼다(작성일 2026.12.20 12:26 확인).

  5) kr-golf-0162 자유로컨트리클럽 — 공지 목록을 공식 게시판과 맞춘다
        공식 게시판 목록: 1847(12-15) · 1846(12-02) · 1844(12-01) · 1843(11-16 단체 카트비
        면제 이벤트) · 1841(11-02 12월 이용요금) · 1837(10-08 12월 패키지) · 1836(10-08
        11월 이용요금). 기존 목록에 11-16 '골프패키지' 항목이 잘못 들어가 8건이었고
        오래된 4건의 URL도 엉킨 post(1841) 또는 목록 URL이었다 → 잘못된 1건을 빼고
        나머지 URL을 실제 post로 맞춘다(KO·EN·JP 같은 인덱스 제거).

    python3 scripts/polish_daily_patch_2026_12_21.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# (weekday_min, weekend_min)
MARKET_FIX = {
    "kr-golf-0288": (55000, 60000),   # 예약 탭 최저(티업엔조이 4인 선결제) — 125,000/180,000 되돌림
    "kr-golf-0227": (45000, 70000),   # 9홀×2 4인 기준 12/28 45,000
}

RECENT_0196 = {
    "ko": "동계 단부제 운영안내를 올렸어요\n• 2026년 12월 7일(월)부터 2027년 2월 21일(일)까지 단부제로 운영해요",
    "en": "A winter single-block tee time notice is posted\n• From Monday 7 December 2026 to Sunday 21 February 2027, tee times run in a single block",
    "jp": "冬季単部制運営のご案内を掲載しました\n• 2026年12月7日（月）から2027年2月21日（日）まで単部制で運営します",
}

LINKNINE_428_URL = (
    "https://www.linknine.co.kr/html/company/company04_view.asp"
    "?b_idx=428&GotoPage=1&strSearchWord=&strSearchString="
)

JAYURO = "https://www.jayurocc.com/Board/View?cfgid=notice&page=1&post="
# 기존 0162 목록(8건) 중 잘못 들어간 3번 항목(11-16 골프패키지)을 빼고 남는 4건의 URL
JAYURO_URL_FIX = {
    "26년 12월 단체 카트비 면제 이벤트": JAYURO + "1843",
    "26년 12월 이용요금 안내": JAYURO + "1841",
    "26년 12월 골프패키지 및 리조트 부대시설 이용안내": JAYURO + "1837",
    "26년 11월 이용요금 안내": JAYURO + "1836",
}
JAYURO_DROP_TITLE = "26년 12월 골프패키지 및 리조트 부대시설 이용안내"
JAYURO_DROP_DATE = "2026-11-16"
JAYURO_DROP_INDEX = 3


def lang_briefing(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("briefing", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})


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

    # 2) 0196 recent_notice_text 중복 제거 → 단부제 공지 안내 (KO/EN/JP)
    c = courses["kr-golf-0196"]
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        b = lang_briefing(c, lang)
        if b.get("recent_notice_text") != RECENT_0196[key]:
            b["recent_notice_text"] = RECENT_0196[key]
            log.append(f"0196 recent_notice_text → 단부제 안내({key})")

    # 3) 0227 새 공지 URL 상세 보기
    items = courses["kr-golf-0227"]["briefing"]["notices"]["items"]
    if items and items[0].get("title") == "2027년 1월 그린피 안내" and items[0].get("url") != LINKNINE_428_URL:
        old = items[0].get("url")
        items[0]["url"] = LINKNINE_428_URL
        log.append(f"0227 공지 428 URL 상세 보기로 교체 ({old} → …company04_view.asp)")

    # 4) 0162 공지 목록 정리 (KO/EN/JP 같은 인덱스 제거)
    c = courses["kr-golf-0162"]
    for lang in (None, "en", "jp"):
        b = lang_briefing(c, lang)
        its = (b.get("notices") or {}).get("items") or []
        if lang is None:
            if (len(its) == 8 and its[JAYURO_DROP_INDEX].get("title") == JAYURO_DROP_TITLE
                    and its[JAYURO_DROP_INDEX].get("date") == JAYURO_DROP_DATE):
                its.pop(JAYURO_DROP_INDEX)
                log.append("0162 공지 목록에서 잘못된 11-16 골프패키지 항목 제거")
            for it in its:
                t = it.get("title")
                if t in JAYURO_URL_FIX and it.get("url") != JAYURO_URL_FIX[t]:
                    it["url"] = JAYURO_URL_FIX[t]
                    log.append(f"0162 공지 URL 정정: {t}")
        else:
            if len(its) == 8:
                its.pop(JAYURO_DROP_INDEX)
                log.append(f"0162 {lang} 공지 번역 같은 인덱스 제거")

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
