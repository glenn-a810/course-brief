#!/usr/bin/env python3
"""2026-12-22 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  1) kr-golf-0137 한림안성 — 주말 관측최저가 60,000 → 40,000
        골프덕(골프몬·골팡 최저가) 오늘 화면의 '날짜별 최저가'(전체 요일 1부)는
        12/26(토) 40,000원 · 12/27(일) 60,000원이고, 지금 살 수 있는 매물 2건도
        12/26 09:28·09:42 '9홀 · 양도 · 골프몬 · 1부 40,000원'이다(골프몬 매물
        페이지에서 12/26 09:28 9홀 노캐디 40,000원 확인). 패치가 주말값을 60,000원
        (12/27 값)으로 올렸으나 순수 주말 최저는 40,000원이다.

  2) kr-golf-0252 이븐데일 — 주말 29,750 → 30,000
        29,750원은 인원(k217) '앞으로 2주 날짜별 참고 최저가'(9홀·인원 조건
        상관없이)의 1/3 값이다. 1/2·1/3은 아직 티타임이 없고(카카오골프·인원
        0팀), '날짜별 빈자리 4인·18홀 기준' 표의 순수 주말 최저는 12/27(일)
        30,000원(티업엔조이 선결제, 최저가 카드 확인)이다. 4인 기준 값으로 맞춘다.

  3) kr-golf-0448 스프링베일 — 주중 38,000 → 75,000 (9홀×2 기준 유지)
        패치·기존 값 38,000원은 12/24 09:58 카카오골프 '(4인필수)노캐디+카카오골프
        특가' 9홀 단품 티타임이다. 인원(k432) 페이지의 '9홀×2 최저가' 카드는
        12/24 10:26 스프링 75,000원(티스캐너·카카오·네이버)으로 9홀×2(18홀)
        최저가를 따로 보여 준다. 12/22·23·28·29도 75,000원이 9홀×2 최저가이고
        12/27(일) 85,000원(9홀×2 최저가)과 함께 note 의 '9홀×2(18홀)' 기준에 맞춘다.

  4) kr-golf-0190 더반 — note 를 주중/주말 기준에 맞게 정정 (KO/EN/JP)
        주말 75,000원은 12/27(일) 카카오골프 9홀×2 4인 75,000원(9홀×2 최저가)으로
        맞지만, 주중 39,000원은 12/22 4인 표 최저(카카오골프 9홀 단품 39,000원)로
        주중에는 9홀×2 티타임이 없다. note 가 주중까지 '9홀×2(18홀)'라고 적고 있어
        실제 기준을 드러내도록 바꾼다.

  5) kr-golf-0372 에이원컨트리클럽 — 동계휴장 alert 신설 (2027.01.18~01.21, 01.22 개장)
        오늘 새 공지('동계 휴장 안내입니다.', 2026-12-21, Bid=227)의 본문 이미지에
        휴장기간 2027.1.18(월)~1.21(목) 4일간, 개장일자 2027.1.22(금), '클럽 사정으로
        변경될 수 있음'이 적혀 있다. 패치는 공지 목록만 갱신해 기간 없는 '일정 미상'
        알림으로 잡혔으므로 원문 기간의 alert 를 넣는다. 공지 제목도 게시판 원문
        '동계 휴장 안내입니다.'로 맞춘다.

    python3 scripts/polish_daily_patch_2026_12_22.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# (weekday_min, weekend_min)
MARKET_FIX = {
    "kr-golf-0137": (60000, 40000),   # 주말 60,000 → 40,000 (골프덕 12/26 40,000)
    "kr-golf-0252": (25000, 30000),   # 주말 29,750 → 30,000 (인원 4인 표 12/27)
    "kr-golf-0448": (75000, 85000),   # 주중 38,000(9홀 단품) → 75,000 (9홀×2)
}

NOTE_0190 = {
    "ko": "주말은 9홀 코스를 두 번 도는 9홀×2(18홀) 4인 티타임 가운데 가장 싼 1인 그린피이고, 주중에는 9홀×2 티타임이 없어 9홀 한 번 기준 최저가예요.",
    "en": "On weekends this is the lowest per-person green fee among 4-player tee times for 9 holes × 2 (18 holes), playing the nine-hole course twice. On weekdays no 9-hole × 2 tee times are listed, so the weekday figure is the lowest price for a single nine-hole round.",
    "jp": "週末は9ホールを2回まわる9ホール×2（18ホール）の4人ティータイムのうち最も安い1人グリーンフィーで、平日は9ホール×2のティータイムがないため9ホール1回分の最低料金です。",
}

ALERT_0372_KO = {
    "type": "winter_closure",
    "level": "closure",
    "confirmed": True,
    "summary": "동계휴장이에요 (2027.01.18~2027.01.21, 2027.01.22 개장)",
    "detail": "2027년 1월 18일(월)부터 1월 21일(목)까지 4일간 동계휴장하고, 2027년 1월 22일(금)에 개장해요\n• 코스 개선 작업과 클럽하우스 노후 시설 설비 교체 때문에 휴장해요\n• 클럽 사정에 따라 휴장·개장 일정이 바뀔 수 있어요",
    "period": {"from": "2027-01-18", "to": "2027-01-21", "reopen": "2027-01-22"},
    "checked_at": "2026-12-22",
    "source_url": "https://www.a-onecc.co.kr/info_newnoticeView.asp?bType=news&Bid=227",
    "source_file": "공식 공지사항(동계 휴장 안내입니다., 2026.12.21)",
    "raw": "동계 휴장 안내 — 휴장기간 2027.1.18(월)~1.21(목) *4일간 / 개장일자 2027.1.22(금) / 상기 휴장 및 개장 일정은 클럽 사정으로 인하여 변경될 수 있습니다",
}

ALERT_0372 = {
    "ko": {
        "summary": ALERT_0372_KO["summary"],
        "detail": ALERT_0372_KO["detail"],
    },
    "en": {
        "summary": "Winter closure 2027.01.18–2027.01.21; reopens 2027.01.22",
        "detail": "The course is closed for winter for four days from Monday 18 January to Thursday 21 January 2027 and reopens on Friday 22 January 2027.\n• The closure is for course improvement work and replacement of aging clubhouse facilities.\n• The closure and reopening dates may change depending on club circumstances.",
    },
    "jp": {
        "summary": "冬季休業 2027.01.18〜2027.01.21、2027.01.22 開場",
        "detail": "2027年1月18日（月）から1月21日（木）まで4日間、冬季休業し、2027年1月22日（金）に開場します。\n• コース改修工事とクラブハウスの老朽設備の入替えのため休業します。\n• 休業・開場の日程はクラブの事情により変更になる場合があります。",
    },
}

TITLE_0372 = ("동계 휴장 안내예요.", "동계 휴장 안내입니다.")


def lang_fee(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("fee", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {})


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

    # 2) 0190 note — 주중(9홀 단품)/주말(9홀×2) 기준 반영 (KO/EN/JP)
    c = courses["kr-golf-0190"]
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        mk = lang_fee(c, lang).setdefault("market", {})
        if mk.get("note") != NOTE_0190[key]:
            mk["note"] = NOTE_0190[key]
            log.append(f"0190 note 기준 문구({key})")

    # 3) 0372 동계휴장 alert 신설 + 공지 제목 원문 (KO/EN/JP)
    c = courses["kr-golf-0372"]
    if c["briefing"].get("alert") != ALERT_0372_KO:
        c["briefing"]["alert"] = json.loads(json.dumps(ALERT_0372_KO, ensure_ascii=False))
        log.append("0372 동계휴장 alert 신설(2027-01-18~2027-01-21, 01-22 개장)")
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        b = lang_briefing(c, lang)
        al = b.get("alert")
        if not isinstance(al, dict):
            al = {}
            b["alert"] = al
        for fld in ("summary", "detail"):
            if al.get(fld) != ALERT_0372[key][fld]:
                al[fld] = ALERT_0372[key][fld]
                log.append(f"0372 alert {fld}({key})")
    its = (c["briefing"].get("notices") or {}).get("items") or []
    if its and its[0].get("title") == TITLE_0372[0]:
        its[0]["title"] = TITLE_0372[1]
        log.append("0372 공지 제목 게시판 원문으로 정정")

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
