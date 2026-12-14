#!/usr/bin/env python3
"""2026-12-15 일일 패치 후처리 — 공식 1차 출처 대조로 찾은 오귀속·문구 정정.

1) 오시아노(0041) — 관측최저가 URL 이 `teepickgolf.com` 의 '해남 파인비치cc' 페이지였다.
   오시아노는 같은 사업장(주식회사 파인비치, 해남 화원면 시아로 224, 061-530-7700)이
   파인·비치·오시아노 27홀을 함께 운영하는 단지의 9홀 코스로, 티픽 페이지 자체가 다른
   골프장으로 잘못 연결된 것은 아니다. 다만 공개 예약처(인원 `k352`)에는 12월에 파인·비치
   18홀 티타임만 올라오고 오시아노 9홀 티타임은 없다. 9홀 값으로 쓸 수 있는 시세가
   아니므로 값을 비우고, 오귀속으로 읽히던 URL 을 단지(27홀) 페이지로 바꾸고 사유를 적는다.

2) 안동레이크(0326) — 공지 목록에 날짜가 비어 있고 URL 이 카카오골프인 항목
   '동계 이벤트와 2인 플레이 안내' 가 있었다. 공식 이벤트 게시판의 실제 공지는
   '윈터 라운드 데이 이벤트 안내'(2026-12-07)이며, 1월 9~31일 구간의 혜택은
   '원 플러스 원 — 그린피 50% 할인 + 마일리지 적립'으로 적혀 있다(원문).
   '한 번 더 라운드'로 옮겨 적었던 요약을 원문 혜택으로 바로잡고, 공지 항목의
   제목·게시일·URL 을 공식 원문으로 바꾼다. 2인 플레이는 공식 원문에 '전화 예약에 한함'
   조건이 있어 함께 적는다.

3) 글렌로스(0171) — 공식 요금표 페이지가 '(27. 1. 1 적용)' 표로 바뀌어 카트료가 팀당
   110,000원으로 올라간다. 지금 쓰는 100,000원은 2026년 요금이므로 값은 그대로 두고,
   관리자용 근거에 적용 시점을 남긴다.

4) 오시아노(0041) 요금 메모가 카트비를 팀당 150,000원이라고 적고 있었는데, 이 값은 캐디피이고
   카트비는 공식·공개 자료에서 확인되지 않는다(요금 카드도 '카트 요금 미확인'으로 표시된다).
   같은 기록의 캐디피 값(150,000원/팀)에 맞춰 문구를 바로잡는다.

5) 알림 카드와 공지 요약이 같은 일정·요금을 두 번 적고 있던 6곳(0144·0162·0241·0366·0396·0479)
   을 정리한다. 알림에 없는 내용만 남기고, 남는 내용이 없으면 요약 칸을 비운다(화면은 카드를
   그리지 않는다).

    python3 scripts/polish_daily_patch_2026_12_15.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
DATE = "2026-12-15"

OSIANO_MARKET = {
    "ko": {
        "source": "공개 예약 시세 없음(9홀·동계 휴장)",
        "url": "https://inwon.kr/c/k352?d=2026-12-15",
        "note": "오시아노는 파인비치골프링크스 안의 9홀 코스예요. 12월은 오시아노 코스가 동계 휴장이라 같은 단지의 파인·비치 18홀로 운영하고, 공개 예약처에도 파인·비치 18홀 티타임만 올라와요. 그래서 오시아노 9홀 시세는 비워 두었어요.",
    },
    "en": {
        "source": "No public market price (9 holes, closed in winter)",
        "note": "Oceano is the 9-hole course inside Pine Beach Golf Links. In December the Oceano course is closed for winter and the complex runs its Pine and Beach 18 holes, so public booking channels list only Pine/Beach 18-hole tee times. No market price is shown for the 9-hole Oceano course.",
    },
    "jp": {
        "source": "公開予約の相場なし（9ホール・冬季休場）",
        "note": "オシアノはパインビーチゴルフリンクス内の9ホールコースです。12月はオシアノコースが冬季休場のため同じ施設のパイン・ビーチ18ホールで営業し、公開予約サイトにもパイン・ビーチ18ホールのティータイムしか掲載されません。そのため9ホールのオシアノの相場は空欄にしています。",
    },
}

ANDONG_EVENT_URL = "https://golf.gtc.co.kr/ANDONGLAKE/lounge/lounge_event_view.asp?type=2&idx=31"
ANDONG_NEWS_URL = "https://golf.gtc.co.kr/ANDONGLAKE/lounge/lounge_news_view.asp?type=1&idx=135"

ANDONG_TEXT = {
    "ko": {
        "recent_notice_text": (
            "12월 19일부터 1월 31일까지 동계 이벤트를 진행해요\n"
            "• 12월 19일~1월 8일: 그린피 50% 할인(경상북도 국립경국대학교 의과대학 유치 기념)\n"
            "• 1월 9일~31일: 원 플러스 원 이벤트로 그린피 50% 할인과 마일리지 적립\n"
            "• 12월 19일~1월 31일: 동계 2인 플레이 운영(2인 그린피에 카트비는 따로, 전화 예약만)"
        ),
        "two_player_value": "12월 19일~1월 31일에는 2인 플레이를 받아요(2인 그린피에 카트비는 따로, 전화 예약만)",
    },
    "en": {
        "recent_notice_text": (
            "A winter event runs from 19 December to 31 January\n"
            "• 19 December–8 January: 50% off green fees (marking the push for a national medical school in Gyeongbuk)\n"
            "• 9–31 January: a one-plus-one event with 50% off green fees and mileage accrual\n"
            "• 19 December–31 January: two-player rounds are available (two-player green fee, cart fee separate, phone booking only)"
        ),
        "two_player_value": "Two-player rounds are accepted from 19 December to 31 January (two-player green fee, cart fee separate, phone booking only)",
    },
    "jp": {
        "recent_notice_text": (
            "12月19日から1月31日まで冬季イベントを実施します\n"
            "• 12月19日〜1月8日：グリーンフィー50%割引（慶尚北道の国立慶国大学医学部誘致記念）\n"
            "• 1月9日〜31日：ワンプラスワンイベントでグリーンフィー50%割引とマイル積立\n"
            "• 12月19日〜1月31日：冬季2人プレーを実施（2人グリーンフィー、カート代は別、電話予約のみ）"
        ),
        "two_player_value": "12月19日〜1月31日は2人プレーを受け付けます（2人グリーンフィー、カート代は別、電話予約のみ）",
    },
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 오시아노(0041)
    c = by["kr-golf-0041"]
    market = c.setdefault("fee", {}).setdefault("market", {})
    market["source"] = OSIANO_MARKET["ko"]["source"]
    market["url"] = OSIANO_MARKET["ko"]["url"]
    market["note"] = OSIANO_MARKET["ko"]["note"]
    market["weekday_min"] = None
    market["weekend_min"] = None
    market["checked_at"] = DATE
    for lang in ("en", "jp"):
        node = c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {}).setdefault("market", {})
        node["source"] = OSIANO_MARKET[lang]["source"]
        node["note"] = OSIANO_MARKET[lang]["note"]
    c.setdefault("meta", {})["polish_2026_12_15"] = "관측최저가 오귀속 정정 — 9홀 오시아노 시세 비움, 단지(파인비치) 페이지로 URL 정정"
    log.append("0041 오시아노: 시세 비움 유지, URL → inwon.kr/c/k352(파인비치골프링크스 27홀)")

    # 2) 안동레이크(0326)
    c = by["kr-golf-0326"]
    items = c.setdefault("briefing", {}).setdefault("notices", {}).setdefault("items", [])
    fixed = []
    for it in items:
        if it.get("title") == "동계 이벤트와 2인 플레이 안내":
            it["title"] = "윈터 라운드 데이 이벤트 안내"
            it["date"] = "2026-12-07"
            it["url"] = ANDONG_EVENT_URL
        elif it.get("title") == "12월 하반기 입장 요금 안내":
            it["url"] = ANDONG_NEWS_URL
        fixed.append(it)
    c["briefing"]["notices"]["items"] = fixed
    c["briefing"]["recent_notice_text"] = ANDONG_TEXT["ko"]["recent_notice_text"]
    two = c.setdefault("ops", {}).setdefault("two_player", {})
    two["value"] = ANDONG_TEXT["ko"]["two_player_value"]
    two["source_url"] = ANDONG_EVENT_URL
    two["checked_at"] = DATE
    c.setdefault("meta", {})["polish_2026_12_15"] = "공지 원문 정정 — 윈터 라운드 데이 이벤트(원 플러스 원 혜택·2인 플레이 전화 예약 한정)"
    for lang in ("en", "jp"):
        node = c.setdefault("i18n", {}).setdefault(lang, {})
        node.setdefault("briefing", {})["recent_notice_text"] = ANDONG_TEXT[lang]["recent_notice_text"]
        n_items = node["briefing"].setdefault("notices", {}).setdefault("items", [])
        titles = ["Winter round day event", "Entry fees for the second half of December"]
        if lang == "jp":
            titles = ["ウィンターラウンドデイイベント", "12月下半期の入場料金案内"]
        while len(n_items) < len(fixed):
            n_items.append({})
        for i, it in enumerate(fixed):
            if i < 2:
                n_items[i]["title"] = titles[i]
        node.setdefault("ops", {}).setdefault("two_player", {})["value"] = ANDONG_TEXT[lang]["two_player_value"]
    log.append("0326 안동레이크: 공지 제목·게시일·URL 공식 원문으로 정정, 원 플러스 원 혜택·2인 플레이 전화 예약 조건 반영")

    # 3) 글렌로스(0171) — 관리자 근거에 요금표 적용 시점만 남긴다
    c = by["kr-golf-0171"]
    cart = c.setdefault("official_browser", {}).setdefault("cart", {})
    cart["team"] = 100000
    cart["note"] = "2026년 카트료 100,000/팀. 공식 요금표가 '(27. 1. 1 적용)'으로 바뀌어 2027년부터 110,000/팀"
    c.setdefault("meta", {})["polish_2026_12_15"] = "공식 요금표(27.1.1 적용) 대조 — 그린피 210,000/270,000 동일, 카트료는 2027년부터 110,000"
    log.append("0171 글렌로스: 공식 요금표 210,000/270,000 확인(비수기), 카트료 2027년 110,000 예고만 근거에 기록")

    # 4) 오시아노 요금 메모 — 카트비로 잘못 적힌 캐디피 문구
    c = by["kr-golf-0041"]
    c["fee"]["note"] = c["fee"]["note"].replace("카트비는 팀당 150,000원", "캐디피는 팀당 150,000원")
    c["i18n"]["en"]["fee"]["note"] = c["i18n"]["en"]["fee"]["note"].replace(
        "The cart fee is KRW 150,000 per team", "The caddie fee is KRW 150,000 per team")
    c["i18n"]["jp"]["fee"]["note"] = c["i18n"]["jp"]["fee"]["note"].replace(
        "カート代は1組150,000ウォン", "キャディ代は1組150,000ウォン")
    log.append("0041 오시아노: 요금 메모의 '카트비 150,000' → '캐디피 150,000'(카트비는 미확인으로 비움)")

    # 5) 알림 중복 — 알림에 없는 내용만 남긴다(없으면 비움)
    DEDUPE = {
        "kr-golf-0144": ("", "", ""),
        "kr-golf-0162": ("", "", ""),
        "kr-golf-0241": (
            "동계 기간에는 27홀로 운영해요",
            "In winter the club operates 27 holes",
            "冬季期間は27ホールで運営します",
        ),
        "kr-golf-0366": ("", "", ""),
        "kr-golf-0396": ("", "", ""),
        "kr-golf-0479": ("", "", ""),
    }
    for cid, (ko, en, jp) in DEDUPE.items():
        c = by[cid]
        br = c.setdefault("briefing", {})
        br["recent_notice_text"] = ko or None
        for lang, text in (("en", en), ("jp", jp)):
            node = c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})
            node["recent_notice_text"] = text or None
        c.setdefault("meta", {})["polish_2026_12_15"] = (
            "알림 카드와 같은 내용을 두 번 적던 공지 요약 정리" if not ko else "공지 요약에서 알림과 겹치는 부분 제거"
        )
    log.append("0144·0162·0241·0366·0396·0479: 알림 카드와 중복되는 공지 요약 정리")

    for line in log:
        print(line)
    if not args.apply:
        print("(미리보기 — --apply 로 반영)")
        return 0
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장:", os.path.relpath(SOURCE, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
