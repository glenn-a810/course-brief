#!/usr/bin/env python3
"""2026-12-07 일일 패치 검수 후처리.

병합 뒤 공식 1차 출처와 대조해 확인한 문제만 고친다. 여러 번 실행해도 같은 결과가 되도록
현재 값을 확인하고 바꾼다.

1) 소노펠리체 비발디파크 웨스트(kr-golf-0467) — 수신 패치는 '12월 7일부터 동계휴장'으로
   적었지만, 공식 공지사항의 최신 '12월 운영 안내'(2026.11.01, idx=673)는 EAST·WEST 모두
   `기간 11/30~12/13 · 동계휴장 26년 12월 14일(월)~`로 안내한다(12/7 기준은 10/27
   '이스트&웨스트 12월 일괄 오픈 안내'의 옛 일정). 같은 사이트·같은 공지로 이미 12/14로
   잡혀 있는 이스트(kr-golf-0468)와 맞춘다 — 기간·요금 안내 문구·현재 휴장 여부(KO/EN/JP).
2) 휘닉스 컨트리클럽(kr-golf-0461) — 알림에 근거 링크가 비어 있었다. 대조에 쓴 공식
   이용/예약 안내(개장·폐장 표) 주소를 남긴다.

실행: python3 scripts/polish_daily_patch_2026_12_07.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

SONO_WEST_NOTICE = "https://www.sonofelicecc.com/m.newnotice.noticeView.dp/dmparse.dm?idx=673"

MANUAL: dict[str, dict[tuple[str, str], object]] = {
    # 웨스트 동계휴장 12/14 — 공식 최신 12월 운영 안내와 이스트(0468)에 맞춘다
    "kr-golf-0467": {
        ("briefing.alert.period.from", "ko"): "2026-12-14",
        ("briefing.alert.period.to", "ko"): None,
        ("briefing.alert.period.reopen", "ko"): None,
        ("briefing.alert.summary", "ko"): "12월 14일부터 동계휴장, 개장일은 추후 공지",
        ("briefing.alert.detail", "ko"): "웨스트 코스는 12월 13일까지 운영하고 12월 14일부터 동계휴장에 들어가요. 2027년 개장일은 추후 공지예요.",
        ("briefing.alert.currently_closed", "ko"): False,
        ("briefing.alert.checked_at", "ko"): "2026-12-07",
        ("briefing.alert.source_url", "ko"): SONO_WEST_NOTICE,
        ("briefing.alert.raw", "ko"): "비발디파크 WEST / 기간 11/30(월)~12/13(일) / 동계휴장 26년 12월 14일(월)~ / 27년 개장일 추후 공지",
        ("briefing.alert.summary", "en"): "Winter closure from December 14; opening date to be announced",
        ("briefing.alert.detail", "en"): "The West course runs until December 13 and closes for the winter from December 14. The 2027 opening date will be announced later.",
        ("briefing.alert.summary", "jp"): "12月14日から冬季クローズ、開場日は追って案内",
        ("briefing.alert.detail", "jp"): "ウエストコースは12月13日まで運営し、12月14日から冬季クローズに入ります。2027年の開場日は追って案内します。",
        ("fee.note", "ko"): "12월 1일~13일은 단부제(09:50~12:30)로 월~금 170,000원, 토·일 230,000원이에요. 카트비는 일반 100,000원이고 리무진은 운영하지 않아요. 12월 14일부터 동계휴장에 들어가고 2027년 개장일은 따로 알려 준다고 해요.",
        ("fee.note", "en"): "From December 1 to 13 the course runs one round a day (09:50–12:30) at KRW 170,000 on weekdays and 230,000 on Saturdays and Sundays. The cart fee is 100,000 for a standard cart; no limousine cart is offered. The course closes for the winter from December 14 and the 2027 opening date will be announced separately.",
        ("fee.note", "jp"): "12月1日〜13日は単部制（09:50〜12:30）で平日170,000ウォン、土日230,000ウォンです。カート代は一般100,000ウォンで、リムジンは運営していません。12月14日から冬季クローズに入り、2027年の開場日は別途案内するとのことです。",
        ("fee.checked_at", "ko"): "2026-12-07",
    },
    # 휘닉스 — 알림 근거 링크 보완(공식 이용/예약 안내: 2026년 3/6~12/6 운영, 겨울 휴장 12/7~)
    # + 신규 알림의 EN/JP 번역(오늘 새로 생긴 알림인데 번역이 없어 EN/JP 화면에 한국어가 남았다)
    "kr-golf-0461": {
        ("briefing.alert.source_url", "ko"): "https://m.phoenixhnr.co.kr/static/pyeongchang/golf/phoenix-guide",
        ("briefing.alert.source_file", "ko"): "공식 이용/예약 안내(개장·폐장 표)",
        ("briefing.alert.summary", "en"): "2026 season ended December 6; winter closure from December 7",
        ("briefing.alert.detail", "en"): "The 2026 season ran from March 6 to December 6, and the course is closed for the winter from December 7. The reopening date has not been announced yet.",
        ("briefing.alert.summary", "jp"): "2026シーズンは12月6日に終了、12月7日から冬季クローズ",
        ("briefing.alert.detail", "jp"): "2026シーズンは3月6日〜12月6日の営業で、12月7日から冬季クローズに入ります。再開日はまだ案内されていません。",
    },
    "kr-golf-0462": {
        (
            "briefing.alert.summary",
            "en",
        ): "Winter closure from December 7 — reopening date not announced",
        (
            "briefing.alert.detail",
            "en",
        ): "This public course is in the same Phoenix Pyeongchang resort and follows the country club's notice (the 2026 season ended December 6), so it is closed for the winter from December 7. Its reopening date has not been announced.",
        (
            "briefing.alert.summary",
            "jp",
        ): "12月7日から冬季クローズ — 再開日は未案内",
        (
            "briefing.alert.detail",
            "jp",
        ): "フェニックス平昌リゾート内の大衆コースで、カントリークラブの案内（2026シーズンは12月6日に終了）に合わせて12月7日から冬季クローズに入ります。大衆コースの再開日はまだ案内されていません。",
    },
    # 알림 카드와 '공지 요약'이 같은 휴장 사실을 두 번 말하던 구장 — 요약은 휴장 외 소식만 남긴다
    "kr-golf-0182": {
        ("briefing.recent_notice_text", "ko"): "월요영업과 예약스케줄을 안내했어요",
        ("briefing.recent_notice_text", "en"): "The Monday opening and booking schedule was posted",
        ("briefing.recent_notice_text", "jp"): "月曜営業と予約スケジュールのお知らせを掲載しました",
    },
    "kr-golf-0248": {
        ("briefing.recent_notice_text", "ko"): "12월 7~11일 주중 올인원 라운드 패키지를 올렸어요",
        ("briefing.recent_notice_text", "en"): "A weekday all-in-one round package runs from 7 to 11 December",
        ("briefing.recent_notice_text", "jp"): "12月7〜11日の平日オールインワンラウンドパッケージを掲載しました",
    },
    # 우리G.C — 카트비가 9홀 그린피 범위(35,000~50,000/인)로 들어가 있었다. 공식 이용요금표
    # (18홀 24,000원/인, 9홀 12,000원/인)로 바로잡고, 계산기가 쓰는 팀 합계(4인 96,000원)로 넣는다.
    "kr-golf-0310": {
        ("fee.cart.value", "ko"): 96000,
        ("fee.cart.raw", "ko"): "24,000원 / 인(18홀)",
        ("fee.cart.text", "ko"): "18홀 4인 1팀 기준(1인 24,000원)",
        ("fee.cart.label", "ko"): "카트비(18홀)",
        ("fee.note", "en"): "• 25 December uses holiday rates\n• Front and back nine may cost differently when you book 18 holes\n• A KRW 10,000 voucher is offered for 10 or more rounds, until 31 January 2027",
        ("fee.note", "jp"): "• 12月25日は祝日料金です\n• 18ホールを予約すると前半・後半で料金が異なる場合があります\n• 10回以上ラウンドすると1万ウォンの割引券を進呈するイベントを2027年1月31日まで行っています",
    },
    # 더크로스비 — 오늘 새로 적은 12월 요금 메모의 EN/JP 번역
    "kr-golf-0191": {
        ("fee.note", "en"): "December green fees (VAT included).\n• From 1 to 20 December, two rounds a day: KRW 117,000–187,000 on weekdays and 207,000–257,000 at weekends\n• From 21 to 31 December, a single round: KRW 97,000–127,000 on weekdays and 137,000–187,000 at weekends\n• Those not signed up on the website pay KRW 10,000 more, and 25 December uses weekend rates",
        ("fee.note", "jp"): "12月のグリーンフィーです（VAT込み）。\n• 12月1〜20日は2部制で平日11万7千〜18万7千ウォン、週末20万7千〜25万7千ウォンです\n• 12月21〜31日は単部制で平日9万7千〜12万7千ウォン、週末13万7千〜18万7千ウォンです\n• ホームページ未登録の場合はグリーンフィーが1万ウォン高くなり、12月25日は週末料金が適用されます",
    },
}


def get_node(course: dict, lang: str) -> dict:
    return course if lang == "ko" else course.setdefault("i18n", {}).setdefault(lang, {})


def set_path(node: dict, path: str, value) -> None:
    keys = path.split(".")
    cur = node
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    if value is None:
        cur.pop(keys[-1], None)
    else:
        cur[keys[-1]] = value


def read_path(node: dict, path: str):
    cur = node
    for k in path.split("."):
        cur = cur.get(k) if isinstance(cur, dict) else None
    return cur


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    changes: list = []

    for cid, spec in MANUAL.items():
        course = by[cid]
        for (path, lang), value in spec.items():
            node = get_node(course, lang)
            if read_path(node, path) == value:
                continue
            set_path(node, path, value)
            changes.append((cid, lang, path))

    for c in changes:
        print(" ", *c)
    print(f"변경 {len(changes)}건", "(미리보기)" if not args.apply else "(반영)")

    if args.apply:
        json.dump(doc, open(SOURCE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(SOURCE, "a", encoding="utf-8").write("\n")
        print("저장:", SOURCE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
