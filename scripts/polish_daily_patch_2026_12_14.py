#!/usr/bin/env python3
"""2026-12-14 일일 패치 후처리 — 공식 1차 출처 대조와 오귀속 시세 정정.

1) 플라자CC(0184) — 관측 최저가 URL이 인원 `k166`(플라자설악CC, 강원 속초)이었다.
   플라자CC는 경기 용인 남사읍의 `k70`(플라자용인, 회원제 36홀)이며 카카오골프·티스캐너·
   네이버 예약에 정상 매물이 올라온다(12/15 38팀 130,000원~, 토·일 190,000원~).
   값·URL을 k70 기준으로 바로잡는다.

2) 캐슬렉스 하남(0223) — URL이 인원 `k374`(캐슬렉스제주)이었다. 하남 구장은 `k53`
   (캐슬렉스서울, 회원제 18홀)이며 카카오골프·티스캐너·네이버·티업엔조이가 모두
   '예약 안 받음', 양도 서비스(골프몬·골팡)에 4인 팀 문의 후 확정 매물만 있다.
   정상 예약 시세가 아니므로 값을 비우고 사유를 적는다.

3) 통도파인이스트(0373) — 대표 그린피는 11월 정상가(190,000/230,000)인데 기준일이
   2026-12-14로 올라가 있었다. 정상가임을 기준 문구에 밝히고, 12/16~31 비회원 할인
   공지(공식, 2026-12-12) 표를 확인해 메모를 표 구간과 맞춘다.

4) 레이크우드(0138) — 알림 카드가 이미 휴장 기간을 말하는데 공지 요약이 같은 내용을
   다시 적고 있었다. 요약은 새 정보인 동계 단부제(공식 공지 230: 2026.12.11~2027.02.28,
   10:00~12:13 7분 간격, 예약실 09~17시)로 바꾼다.

5) 델피노(0419) — 알림 상세와 공지 요약이 같은 일정을 두 번 적고 있었다. 알림은 일정,
   요약은 공식 동계 운영 안내(2026.11.05)의 티오프·요금·인원 조건으로 나눈다.
   알림 근거 URL도 예약 채널(kakao.golf)에서 공식 공지로 바꾼다.

6) 알펜시아(0457) — 알림 근거 URL이 비어 있어 공식 종합이용요금(3/20~12/13, 11/1~12/13
   주중 230,000·주말 300,000)으로 채운다.

7) 벨포레(0245) — 공지 목록이 게시일 순이 아니어서 최신순으로 정렬한다.

8) 야간 운영란의 ISO 날짜(0112·0247)를 점 표기로 바꾼다.

    python3 scripts/polish_daily_patch_2026_12_14.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

MARKET_NOTE = {
    "ko": "공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. 시간대에 따라 달라질 수 있어요.",
    "en": "The lowest per-person green fee among 4-player, 18-hole tee times on public booking channels. It varies by tee time.",
    "jp": "公開予約サイトに掲載された4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。時間帯により変わります。",
}

CASTLEX_MARKET = {
    "ko": {
        "source": "공개 예약 시세 없음(회원제)",
        "note": "회원제라 공개 예약처에 정상 티타임을 올리지 않아요. 양도 서비스에 올라온 4인 팀 매물만 있어 시세로 쓰지 않았어요. 비회원 예약은 홈페이지에서 매주 월요일 12시에 열려요.",
    },
    "en": {
        "source": "No public market price (members-only)",
        "note": "This members-only course does not list regular tee times on public booking channels. Only resale listings for four-player teams appear, so no market price is shown. Non-member booking opens on the official website every Monday at 12:00.",
    },
    "jp": {
        "source": "公開予約の相場なし（会員制）",
        "note": "会員制のため公開予約サイトに通常のティータイムを掲載していません。譲渡サービスに4人チームの物件のみが出ているため、相場としては表示していません。ビジター予約は公式サイトで毎週月曜12時に始まります。",
    },
}

TONGDO_BASIS = {
    "ko": "1인·18홀 비회원 정상가(2026.11.01 공식 요금표)",
    "en": "Per person, 18 holes, non-member standard rate (official fee table of 2026.11.01)",
    "jp": "1人・18ホールのビジター通常料金（2026.11.01公式料金表）",
}
TONGDO_NOTE = {
    "ko": "12월 16일~31일 비회원 그린피는 18홀 기준 평일 110,000~160,000원(월 1부 110,000원, 화~금 120,000원부터), 주말·공휴일 160,000~180,000원이에요. 카트비 100,000원과 캐디피 140,000원은 팀 기준으로 따로 받아요.",
    "en": "For 16–31 December the non-member green fee is KRW 110,000–160,000 on weekdays (from KRW 110,000 in Monday's first session and KRW 120,000 Tuesday to Friday) and KRW 160,000–180,000 at weekends and on public holidays for 18 holes. The cart fee of KRW 100,000 and the caddie fee of KRW 140,000 are charged per team on top.",
    "jp": "12月16日〜31日のビジターグリーンフィーは18ホール基準で、平日110,000〜160,000ウォン（月曜1部110,000ウォン、火〜金120,000ウォンから）、週末・祝日160,000〜180,000ウォンです。カート代100,000ウォンとキャディ代140,000ウォンはチーム単位で別途かかります。",
}

LAKEWOOD_RECENT = {
    "ko": "동계 단부제 운영 안내를 게시했어요\n• 2026.12.11~2027.02.28은 10:00~12:13(7분 간격) 티오프로 운영해요\n• 코스 컨디션과 예약 상황에 따라 예약한 코스와 다른 코스로 진행될 수 있어요\n• 단부제 기간에도 예약실은 09시~17시에 운영해요",
    "en": "A winter single-block tee time notice is posted\n• From 2026.12.11 to 2027.02.28 tee times run 10:00–12:13 at seven-minute intervals\n• Depending on course conditions and bookings you may play a different course from the one you booked\n• The reservation office stays open 09:00–17:00 during this period",
    "jp": "冬季ワンブロック制運営の案内を掲載しました\n• 2026.12.11〜2027.02.28は10:00〜12:13（7分間隔）のティーオフで運営します\n• コースの状態や予約状況により、予約したコースとは別のコースで進行する場合があります\n• この期間も予約室は09時〜17時に運営します",
}

DELPINO_RECENT = {
    "ko": "동계 운영 안내를 확인했어요\n• 단부제 기간에는 09:50~12:22에 티오프해요\n• 일반 그린피는 단부제가 주중 100,000원·주말 120,000원, 2부제가 110,000원·130,000원이에요\n• 최소 3인부터 예약할 수 있고, 이용일 10일 전 남은 타임은 2인도 가능해요\n• 이용일 5일 전 예약이 5팀 미만이면 쉬어요",
    "en": "The winter operation notice is up\n• During the single-session period tee times run 09:50–12:22\n• Standard green fees are KRW 100,000 on weekdays and KRW 120,000 at weekends in the single-session period, and KRW 110,000 and KRW 130,000 in the two-session period\n• At least three players are required; two players can take remaining times ten days before the round\n• The course stays closed on a day with fewer than five teams booked five days ahead",
    "jp": "冬季運営の案内を確認しました\n• 単部制の期間は09:50〜12:22にティーオフします\n• 一般グリーンフィーは単部制が平日100,000ウォン・週末120,000ウォン、2部制が110,000ウォン・130,000ウォンです\n• 最低3人から予約でき、利用日の10日前の残り枠は2人でも可能です\n• 利用日の5日前に予約が5チーム未満の日は休場します",
}


def get_path(obj, path: str):
    cur = obj
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def set_lang(c: dict, lang: str, path: str, value) -> None:
    base = "" if lang == "ko" else f"i18n.{lang}."
    cur = c
    keys = (base + path).split(".")
    for k in keys[:-1]:
        nxt = cur.get(k)
        if not isinstance(nxt, dict):
            nxt = {}
            cur[k] = nxt
        cur = nxt
    cur[keys[-1]] = value


def sort_notices(c: dict, order: list[int]) -> list[str]:
    """공지 목록을 주어진 순서로 정렬한다(KO/EN/JP 같은 길이일 때만)."""
    out = []
    ko = get_path(c, "briefing.notices.items")
    if not isinstance(ko, list) or len(ko) != len(order):
        return out
    new_ko = [ko[i] for i in order]
    c["briefing"]["notices"]["items"] = new_ko
    for lang in ("en", "jp"):
        items = get_path(c, f"i18n.{lang}.briefing.notices.items")
        if isinstance(items, list) and len(items) == len(order):
            c["i18n"][lang]["briefing"]["notices"]["items"] = [items[i] for i in order]
            out.append(f"0245 i18n.{lang} 공지 정렬")
    out.append("0245 공지 목록 최신순 정렬")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    data = json.load(open(SOURCE, encoding="utf-8"))
    idx = {c["course_id"]: c for c in data["courses"]}
    changes: list[str] = []

    # 1) 플라자CC — k166(플라자설악) → k70(플라자용인)
    c = idx["kr-golf-0184"]
    m = c["fee"]["market"]
    m["url"] = "https://inwon.kr/c/k70"
    m["weekday_min"] = 130000
    m["weekend_min"] = 190000
    m["checked_at"] = "2026-12-14"
    for lang in ("ko", "en", "jp"):
        set_lang(c, lang, "fee.market.note", MARKET_NOTE[lang])
    changes.append("0184 플라자CC — 인원 k166(플라자설악)→k70(플라자용인), 130,000/190,000")

    # 2) 캐슬렉스 하남 — k374(캐슬렉스제주) → k53(캐슬렉스서울), 양도 매물뿐이라 값 비움
    c = idx["kr-golf-0223"]
    m = c["fee"]["market"]
    m["url"] = "https://inwon.kr/c/k53"
    m["weekday_min"] = None
    m["weekend_min"] = None
    m["checked_at"] = "2026-12-14"
    for lang in ("ko", "en", "jp"):
        set_lang(c, lang, "fee.market.source", CASTLEX_MARKET[lang]["source"])
        set_lang(c, lang, "fee.market.note", CASTLEX_MARKET[lang]["note"])
    changes.append("0223 캐슬렉스 하남 — k374(제주)→k53(서울), 양도 매물뿐이라 시세 비움")

    # 3) 통도파인이스트 — 정상가 기준 표기 + 12/16~31 공지 반영
    c = idx["kr-golf-0373"]
    for lang in ("ko", "en", "jp"):
        set_lang(c, lang, "fee.basis", TONGDO_BASIS[lang])
        set_lang(c, lang, "fee.note", TONGDO_NOTE[lang])
    c["fee"]["source_url"] = "https://www.tongdocc.co.kr/board/view.asp?idx=1,006"
    changes.append("0373 통도파인 — 대표가는 정상가임을 밝히고 12/16~31 공지 구간 반영")

    # 4) 레이크우드 — 알림과 겹치던 휴장 재서술을 단부제 안내로 교체
    c = idx["kr-golf-0138"]
    for lang in ("ko", "en", "jp"):
        set_lang(c, lang, "briefing.recent_notice_text", LAKEWOOD_RECENT[lang])
    c["briefing"]["alert"]["checked_at"] = "2026-12-14"
    changes.append("0138 레이크우드 — 공지 요약을 동계 단부제로 교체(휴장 중복 제거)")

    # 5) 델피노 — 알림·요약 중복 분리, 근거 URL을 공식 공지로
    c = idx["kr-golf-0419"]
    for lang in ("ko", "en", "jp"):
        set_lang(c, lang, "briefing.recent_notice_text", DELPINO_RECENT[lang])
    c["briefing"]["alert"]["source_url"] = "https://www.sonofelicecc.com/m.newnotice.noticeView.dp/dmparse.dm?idx=675"
    items = get_path(c, "briefing.notices.items")
    if isinstance(items, list) and items:
        items[0]["url"] = "https://www.sonofelicecc.com/m.newnotice.noticeView.dp/dmparse.dm?idx=675"
    changes.append("0419 델피노 — 알림/요약 중복 분리, 동계 운영 공지 URL 연결")

    # 6) 알펜시아 — 알림 근거 URL 채움
    c = idx["kr-golf-0457"]
    c["briefing"]["alert"]["source_url"] = "https://www.alpensia.com/guide/total-use-cost-golf.do"
    changes.append("0457 알펜시아 — 알림 근거 URL(공식 종합이용요금) 추가")

    # 7) 벨포레 — 공지 최신순 정렬
    changes += sort_notices(idx["kr-golf-0245"], [0, 2, 1, 3, 4, 5])

    # 8) 야간 운영란 ISO 날짜 → 점 표기
    for cid in ("kr-golf-0112", "kr-golf-0247"):
        c = idx[cid]
        for lang in ("ko", "en", "jp"):
            base = "" if lang == "ko" else f"i18n.{lang}."
            path = f"{base}course.night_light"
            val = get_path(c, path)
            if isinstance(val, str) and "2026-" in val:
                set_lang(c, lang, "course.night_light", val.replace("2026-", "2026."))
                changes.append(f"{cid} course.night_light 날짜 표기({lang})")

    for line in changes:
        print(" -", line)
    print("변경", len(changes), "건", "· apply" if args.apply else "· preview")
    if args.apply:
        json.dump(data, open(SOURCE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("저장:", SOURCE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
