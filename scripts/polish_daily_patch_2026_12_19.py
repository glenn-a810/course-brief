#!/usr/bin/env python3
"""2026-12-19 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  공휴일(12/25·1/1) 버킷이 주말 최저를 끌어내린 구장 — 순수 토·일 최저로 정정
      인원(inwon.kr) 2주 참고 최저가의 주말 버킷에 12/25(성탄절)와 1/1(신정) 공휴일 값이
      포함돼, 토·일 최저보다 낮은 공휴일 가격이 weekend_min 으로 들어온 구장들이다.
      CourseBrief 규칙(공휴일가 제외·순수 주말 기준)에 맞춰 토·일 최저로 되돌린다.
        `0019` 보성CC 83,200 → 88,400 (1/2·1/3 토·일)
        `0073` 클럽72(바다) 65,000 → 70,000 (1/2·1/3)
        `0082` 오르비스 90,000 → 110,000 (1/2·1/3)
        `0315` 마스터피스 80,000 → 100,000
        `0345` 포항CC 80,000 → 110,000
        `0367` 다이아몬드 67,500 → 79,900
        `0401` 골프존카운티오라 150,000 → 130,000 (12/25 공휴일 150,000 → 1/2 토 130,000)
        `0408` 아덴힐 99,000 → 119,000
        `0410` 에코랜드 130,000 → 160,000
        `0435` 오크밸리 100,000 → 120,000
        `0506` 크리스밸리 70,000 → 80,000
      티픽골프장: `0130` 안성베네스트 일반대중홀 80,000 → 129,000
        (12/25 공휴일 9시 8만 → 주말 최저 12.9만, 12/19·12/20 실측)
      `0074` 클럽72(하늘): 주말 값이 평일 값(110,000)으로 들어와 130,000 으로 정정(토·일 13만).

  kr-golf-0288 마론
      패치가 130,000/140,000(티스캐너·네이버 정상 예약가)으로 올렸지만, 인원 날짜표의
      4인 18홀 예약 최저는 12/22~24 55,000원 · 12/20·12/26 60,000원이다(티업엔조이
      4인 선결제 특가, 예약 탭 기준). 12-16·12-18 검수와 같은 기준(공개 예약처 최저)으로
      55,000/60,000 으로 되돌린다.

  kr-golf-0030 웨스트오션CC
      공식 공지 이미지 본문은 '시설 보수 공사로 2027년 1월 4~7일 휴장'이다.
      알림 상세의 '기상 상황에 따라 일정이 바뀔 수 있어요'는 공지에 없어 공지 문구로
      바꾸고, 알림이 말하는 휴장을 recent_notice_text 첫 불릿이 같은 말로 반복해 지운다
      (KO/EN/JP).

  kr-golf-0262 센테리움
      동계휴장 미확인 알림 확인일을 2026-12-19 로 올리고, '가장 최근 공지는 1~2월 그린피
      안내' 문구를 12-17 이벤트 공지가 올라온 현 상태에 맞게 다듬는다(KO/EN/JP).

  kr-golf-0500 전주샹그릴라
      recent_notice_text 첫 줄의 게시일 머리말("2026.12.18 … 2026.12.17 …")을 지우고,
      새 공지 2건의 URL을 게시판 목록이 아닌 상세 페이지로 바꾼다(KO/EN/JP).

  9홀×2 표기 통일
      `fee.market.note` 의 9홀 코스 기준 문구가 "18홀(9홀×2)" 와 "9홀×2(18홀)" 두 가지로
      섞여 있어 "9홀×2(18홀)" 로 통일한다(KO/EN/JP, `0255` 특수 문구 포함).

    python3 scripts/polish_daily_patch_2026_12_19.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# 공휴일 버킷이 끌어내린 weekend_min → 순수 토·일 최저
WEEKEND_FIX = {
    "kr-golf-0019": 88400,
    "kr-golf-0073": 70000,
    "kr-golf-0082": 110000,
    "kr-golf-0315": 100000,
    "kr-golf-0345": 110000,
    "kr-golf-0367": 79900,
    "kr-golf-0401": 130000,
    "kr-golf-0408": 119000,
    "kr-golf-0410": 160000,
    "kr-golf-0435": 120000,
    "kr-golf-0506": 80000,
    "kr-golf-0130": 129000,
    "kr-golf-0074": 130000,
}

NOTE_9X2_OLD = {
    "ko": "9홀 코스를 두 번 도는 18홀(9홀×2) 4인 티타임 가운데 가장 싼 1인 그린피예요. 9홀 한 번 요금과는 달라요.",
    "en": "The lowest per-person green fee among 4-player 18-hole tee times played as two rounds of the nine-hole course (9 holes × 2). It differs from the price for a single nine-hole round.",
    "jp": "9ホールコースを2回回る18ホール（9ホール×2）の4人ティータイムのうち、最も安い1人グリーンフィーです。9ホール1回の料金とは異なります。",
}
NOTE_9X2_NEW = {
    "ko": "9홀 코스를 두 번 도는 9홀×2(18홀) 4인 티타임 가운데 가장 싼 1인 그린피예요. 9홀 한 번 요금과는 달라요.",
    "en": "The lowest per-person green fee among 4-player tee times for 9 holes × 2 (18 holes), playing the nine-hole course twice. It differs from the price for a single nine-hole round.",
    "jp": "9ホールを2回まわって18ホールを回る9ホール×2（18ホール）の4人ティータイムのうち、最も安い1人グリーンフィーです。9ホール1回の料金とは異なります。",
}

ALERT_0030 = {
    "ko": "시설 보수 공사로 2027년 1월 4일(월)부터 1월 7일(목)까지 휴장해요.",
    "en": "The course is closed from Monday 4 January to Thursday 7 January 2027 for facility maintenance work.",
    "jp": "施設補修工事のため、2027年1月4日（月）から1月7日（木）まで休場します。",
}
RECENT_0030_DROP = {
    "ko": "• 2027년 1월 4일(월)~7일(목) 동계휴장 안내가 새로 올라왔어요\n",
    "en": "• A winter closure from Monday 4 to Thursday 7 January 2027 was newly posted\n",
    "jp": "• 2027年1月4日（月）〜7日（木）の冬季休場案内が新しく掲載されました\n",
}
ALERT_0262_DETAIL = {
    "ko": "지난 시즌에는 2025년 12월 17일 동계휴장 안내가 있었어요. 이번 시즌 휴장 공지는 아직 없고, 최근 공지는 1~2월 그린피와 이벤트 안내예요.",
    "en": "Last season the winter closure notice came on 17 December 2025. No closure notice for this season yet; the latest notices cover January–February green fees and events.",
    "jp": "前シーズンは2025年12月17日に冬季休場の案内がありました。今シーズンの休場案内はまだなく、最近のお知らせは1〜2月のグリーンフィーとイベント案内です。",
}
RECENT_0500 = {
    "ko": ("2026.12.18 제5차 홀인원 챌린지 대회 안내와 2026.12.17 주중 3+1 이벤트 공지가 올라왔어요",
           "제5차 홀인원 챌린지 대회 안내와 주중 3+1 이벤트 공지가 새로 올라왔어요"),
    "en": ("Notices on the 5th Hole-in-One Challenge (posted 2026.12.18) and a weekday 3+1 event (posted 2026.12.17) went up",
           "A notice on the 5th Hole-in-One Challenge and a weekday 3+1 event went up"),
    "jp": ("2026.12.18に第5回ホールインワンチャレンジ大会、2026.12.17に平日3+1イベントのお知らせが掲載されました",
           "第5回ホールインワンチャレンジ大会と平日3+1イベントのお知らせが新しく掲載されました"),
}
URL_0500 = {
    "제5차 홀인원 챌린지 대회 안내": "https://www.jeonjucc.co.kr/html/company/company04_view.asp?b_idx=415&GotoPage=1",
    "주중3+1이벤트": "https://www.jeonjucc.co.kr/html/company/company04_view.asp?b_idx=414&GotoPage=1",
}


def lang_briefing(c: dict, lang: str | None) -> dict:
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

    # 1) 공휴일 버킷 → 순수 주말 최저
    for cid, want in WEEKEND_FIX.items():
        c = courses[cid]
        m = c["fee"]["market"]
        old = m.get("weekend_min")
        if old != want:
            m["weekend_min"] = want
            log.append(f"{cid[-4:]} weekend_min {old} → {want} (공휴일가 제외·순수 주말)")

    # 2) 0288 마론 — 정상 예약가 → 공개 예약처 최저
    c = courses["kr-golf-0288"]
    m = c["fee"]["market"]
    if (m.get("weekday_min"), m.get("weekend_min")) != (55000, 60000):
        log.append(f"0288 마론 {m.get('weekday_min')}/{m.get('weekend_min')} → 55000/60000")
        m["weekday_min"], m["weekend_min"] = 55000, 60000

    # 3) 9홀×2 표기 통일 — fee.market.note
    for cid, c in courses.items():
        for lang in (None, "en", "jp"):
            fee = (c.get("fee") if lang is None else ((c.get("i18n", {}) or {}).get(lang, {}) or {}).get("fee", {})) or {}
            mk = fee.get("market") or {}
            note = mk.get("note")
            if not note:
                continue
            key = lang or "ko"
            new = note
            if note == NOTE_9X2_OLD[key]:
                new = NOTE_9X2_NEW[key]
            elif cid == "kr-golf-0255":
                if lang is None:
                    new = note.replace("9홀과 18홀(9홀×2) 티타임", "9홀과 9홀×2(18홀) 티타임")
                elif lang == "en":
                    new = note.replace("nine-hole and 18-hole (9 holes × 2) tee times", "nine-hole and 9 holes × 2 (18 holes) tee times")
                else:
                    new = note.replace("9ホールと18ホール（9ホール×2）のティータイム", "9ホールと9ホール×2（18ホール）のティータイム")
            if new != note:
                mk["note"] = new
                log.append(f"{cid[-4:]} note 9홀×2(18홀) 표기 통일({key})")

    # 4) 0300 웨스트오션 — 알림 상세·최근 공지 중복 정리
    c = courses["kr-golf-0030"]
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        b = lang_briefing(c, lang)
        a = b.get("alert")
        if a is not None:
            a["detail"] = ALERT_0030[key]
        rt = b.get("recent_notice_text")
        if rt and RECENT_0030_DROP[key] in rt:
            b["recent_notice_text"] = rt.replace(RECENT_0030_DROP[key], "")
    log.append("0030 웨스트오션 알림 상세 공지 문구로 정정 · 최근 공지 휴장 중복 불릿 제거(KO/EN/JP)")

    # 5) 0262 센테리움 — 동계휴장 미확인 알림 확인일·문구 갱신
    c = courses["kr-golf-0262"]
    c["briefing"]["alert"]["checked_at"] = "2026-12-19"
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        a = lang_briefing(c, lang).get("alert")
        if a is not None:
            a["detail"] = ALERT_0262_DETAIL[key]
    log.append("0262 센테리움 동계휴장 미확인 알림 확인일 2026-12-19 · 문구 갱신(KO/EN/JP)")

    # 6) 0500 전주샹그릴라 — 최근 공지 게시일 머리말 제거 · 공지 URL 상세로
    c = courses["kr-golf-0500"]
    for lang in (None, "en", "jp"):
        key = lang or "ko"
        b = lang_briefing(c, lang)
        rt = b.get("recent_notice_text")
        old, new = RECENT_0500[key]
        if rt and old in rt:
            b["recent_notice_text"] = rt.replace(old, new)
    for it in (c["briefing"].get("notices") or {}).get("items") or []:
        if it.get("title") in URL_0500:
            it["url"] = URL_0500[it["title"]]
    log.append("0500 전주샹그릴라 recent_notice_text 게시일 머리말 제거(KO/EN/JP) · 새 공지 URL 상세로")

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
