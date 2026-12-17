#!/usr/bin/env python3
"""2026-12-18 일일 패치 후처리 — 1차 출처 대조에서 확인된 문구·값 정정.

오늘 패치를 그대로 두면 화면 문구가 사실과 어긋나는 곳만 고친다(모두 KO/EN/JP 함께).

  kr-golf-0326 안동레이크
      주말 관측값 135,000 을 비운다(패치의 `weekend_min: null` 은 `apply_daily_patch.py`
      가 덮어쓰지 않아 소스에 그대로 남아 있다). note 는 "공개 예약처에 올라온 …" 문장
      대신, 오늘 확인한 사실(티타임 없음)과 마지막 확인값·공식 주말가를 적는다.

  kr-golf-0022 순천CC · kr-golf-0113 남양주CC(P9)
      인원 페이지의 티타임 표기는 `9홀×2`(9홀 코스를 두 번 = 18홀)이고 값도 그 기준이다.
      패치 note 의 "9홀 티타임만 공개돼 있어요" 는 9홀 한 번으로 읽히므로, 유니밸리(0316)와
      같은 문구로 맞춘다.

  kr-golf-0132 에덴블루
      패치가 89,900/89,900(오늘 12/18 카카오골프 예약 최저)으로 올렸지만, 인원 날짜표의
      4인 18홀 예약 최저는 12/21~24 48,675원 · 12/19~20 56,175원이다(티업엔조이 회원가,
      양도 탭은 48,000원~ 로 따로 표시). 48,675 이 양도 티라는 리포트 설명은 사실이 아니므로
      값은 직전 값으로 되돌리고 note 만 정확히 쓴다.

  kr-golf-0018 클린밸리
      공지 목록이 게시판과 다르다 — 없는 글("1~2월 동절기 이용요금 안내", 2026-12-02)이
      들어 있고 "11월~12월 이용요금안내" 게시일이 2026-11-02 로 틀리며 12월 특가이벤트
      (2026.12.10)가 빠졌다. 게시판 순서대로 9건으로 맞춘다.

  kr-golf-0019 보성CC
      공지 6번째 제목이 게시판과 다르다("동절기 2인플레이 패키지 이벤트안내" →
      "12월 1박2일 · 1박18홀 골프패키지 이벤트", 2026-10-26).

  kr-golf-0420 파인리즈
      공지 목록을 게시일 최신순으로 정렬하고(네트워크 점검 12-07 이 11-30 뒤에 있었다),
      recent_notice_text 의 게시일 머리말과 "공지에서 확인해 주세요" 를 공지 내용
      (매주 일요일·12/25·1/1 예약실 휴무)으로 바꾼다.

  kr-golf-0463 비콘힐스
      recent_notice_text 앞의 게시일 머리말("2026.12.17 ") 제거.

  kr-golf-0255 오창 에딘버러
      공식 12월 그린피 이미지의 요일 구분은 `월,화,수,목` 인데 패치가 `월~수` 로 적었다.

  kr-golf-0091 썬힐
      "3인으로 내장하면 특가가 적용되지 않아요" 는 인원 페이지에서 확인되지 않아 뺀다.

  kr-golf-0113 공지
      `[양평TPC]` 글이 남양주CC 공지로 들어와 있다(다른 구장 게시판 unit=100 글).
      KO/EN/JP 목록과 tags 에서 지운다.

    python3 scripts/polish_daily_patch_2026_12_18.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

CLEAN = "https://www.muancleanvalley.com/04customers/customers01.asp"


def clean_url(idx: int) -> str:
    return f"https://www.muancleanvalley.com/04customers/content.asp?bbstype=1&intIdx={idx}"


CLEAN_NOTICES = [
    {"title": "1~2월 동절기 이벤트 요금 안내", "date": "2026-12-14", "url": clean_url(1646)},
    {"title": "11월~12월 이용요금안내", "date": "2026-12-14", "url": clean_url(1645)},
    {"title": "12월 특가이벤트", "date": "2026-12-10", "url": clean_url(1643)},
    {"title": "동절기 이벤트", "date": "2026-12-02", "url": clean_url(1640)},
    {"title": "12월 1부 특가이벤트", "date": "2026-11-30", "url": clean_url(1637)},
    {"title": "2027년 연단체(연부킹) 모집안내", "date": "2026-10-08", "url": clean_url(1633)},
    {"title": "가을 특가 추가 이벤트", "date": "2026-09-29", "url": clean_url(1622)},
    {"title": "가을 특가 이벤트", "date": "2026-09-15", "url": clean_url(1621)},
    {"title": "9월~10월 이용요금안내", "date": "2026-09-08", "url": clean_url(1620)},
]

CLEAN_NOTICES_EN = [
    "January–February winter event rate guidance",
    "November–December rate guidance",
    "December special offer",
    "Winter event",
    "December first-round special event",
    "2027 annual group booking recruitment guidance",
    "Autumn special offer extra event",
    "Autumn special offer event",
    "September–October rate guidance",
]
CLEAN_NOTICES_JP = [
    "1〜2月 冬季イベント料金のご案内",
    "11月〜12月 利用料金のご案内",
    "12月 特別価格イベント",
    "冬季イベント",
    "12月 1部 特別価格イベント",
    "2027年 年間団体（年予約）募集のご案内",
    "秋 特別価格 追加イベント",
    "秋 特別価格イベント",
    "9月〜10月 利用料金のご案内",
]

NOTE_9X2 = {
    "ko": "9홀 코스를 두 번 도는 18홀(9홀×2) 4인 티타임 가운데 가장 싼 1인 그린피예요. 9홀 한 번 요금과는 달라요.",
    "en": "The lowest per-person green fee among 4-player 18-hole tee times played as two rounds of the nine-hole course (9 holes × 2). It differs from the price for a single nine-hole round.",
    "jp": "9ホールコースを2回回る18ホール（9ホール×2）の4人ティータイムのうち、最も安い1人グリーンフィーです。9ホール1回の料金とは異なります。",
}

NOTE_0326 = {
    "ko": "지금은 공개 예약처에 4인 18홀 티타임이 올라와 있지 않아요. 주중 값은 마지막으로 확인된 값이고, 주말 값은 비워 두었어요. 2026.12.16~2026.12.31 공식 주말 그린피는 토요일 110,000원, 일요일 105,000원이에요.",
    "en": "No 4-player, 18-hole tee times are listed on public booking channels right now. The weekday figure is the last confirmed low, and the weekend figure is left empty. Official weekend green fees from 16 to 31 December 2026 are KRW 110,000 on Saturdays and KRW 105,000 on Sundays.",
    "jp": "現在、公開予約サイトに4人・18ホールのティータイムは掲載されていません。平日の金額は最後に確認した価格で、週末の金額は空けています。2026.12.16〜2026.12.31の公式な週末グリーンフィーは土曜110,000ウォン、日曜105,000ウォンです。",
}

NOTE_0132 = {
    "ko": "공개 예약처에 올라온 4인 18홀 예약 티타임 가운데 가장 싼 1인 그린피예요. 양도 매물은 빼고 봤고, 회원가로 예약할 수 있는 티가 가장 낮아요.",
    "en": "The lowest per-person green fee among 4-player, 18-hole booking tee times on public booking channels. Resale listings are excluded, and the lowest ones are member-price tee times.",
    "jp": "公開予約サイトに掲載されている4人・18ホールの予約ティータイムのうち、最も安い1人グリーンフィーです。譲渡の出品は除いており、会員価格で予約できるティーが最も安くなっています。",
}

NOTE_0091 = {
    "ko": "공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. 지금은 겨울 특가로 올라온 50,000원 티가 주중·주말 모두 가장 싸요.",
    "en": "The lowest per-person green fee among 4-player, 18-hole tee times on public booking channels. Right now the KRW 50,000 winter special is the cheapest on both weekdays and weekends.",
    "jp": "公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。現在は冬の特価50,000ウォンのティーが平日・週末とも最も安くなっています。",
}

EN_0420 = [
    "Reservation office closure notice for December 2026 and January 2027",
    "Network maintenance notice",
    "January 2027 golf usage information",
    "Four-player all-in-one package (2026.12.27-2027.1.7)",
    "Merry Golfmas 2026",
    "2026 year-end and new-year package",
    "December 2026 golf usage information",
    "2026-2027 wood-fired fireplace package",
]
JP_0420 = [
    "2026年12月・2027年1月 予約室休業のお知らせ",
    "ネットワーク点検のお知らせ",
    "2027年1月ゴルフ利用案内",
    "4人オールインワンパッケージ（2026.12.27～2027.1.7）",
    "2026年メリーゴルフマス",
    "2026年送旧迎新パッケージ",
    "2026年12月ゴルフ利用案内",
    "2026-2027 暖炉薪パッケージ",
]

RECENT_0420 = {
    "ko": "12월·2027년 1월 예약실 휴무 안내가 올라왔어요\n• 예약실은 매주 일요일과 12월 25일(성탄절), 1월 1일(신정)에 쉬어요 — 그날은 홈페이지나 모바일로 예약해 주세요\n• 2027년 1월 18홀 그린피는 4인 1인당 주중 199,000원·주말 259,000원이에요",
    "en": "A notice on reservation office closures for December 2026 and January 2027 was posted\n• The reservation office is closed every Sunday, on 25 December (Christmas Day) and on 1 January (New Year's Day); please book on the website or in the mobile app on those days\n• January 2027 green fees for 18 holes are KRW 199,000 per person on weekdays and KRW 259,000 on weekends for a four-player group",
    "jp": "12月・2027年1月の予約室休業のお知らせが掲載されました\n• 予約室は毎週日曜日、12月25日（クリスマス）、1月1日（元日）が休みです。その日はホームページかモバイルから予約してください\n• 2027年1月の18ホールグリーンフィーは4人1人あたり平日199,000ウォン・週末259,000ウォンです",
}

RECENT_0463 = {
    "ko": "2027년 1월 이용요금 공지가 올라왔어요\n• 12월 요금은 화~목 80,000원, 금 90,000원, 토·일·공휴일 120,000원이에요\n• 카트비는 팀당 100,000원, 캐디피는 팀당 150,000원이에요",
    "en": "A notice with January 2027 usage fees was posted\n• December green fees are 80,000 won Tuesday to Thursday, 90,000 won on Friday and 120,000 won on Saturdays, Sundays and public holidays\n• Cart fee is 100,000 won per team and caddie fee is 150,000 won per team",
    "jp": "2027年1月の利用料金のお知らせが掲載されました\n• 12月のグリーンフィーは火〜木80,000ウォン、金90,000ウォン、土日・祝日120,000ウォンです\n• カート代は1組100,000ウォン、キャディー代は1組150,000ウォンです",
}


def market_note(course: dict, lang: str | None) -> dict:
    if lang:
        return (((course.get("i18n") or {}).get(lang) or {}).get("fee") or {}).get("market") or {}
    return (course.get("fee") or {}).get("market") or {}


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 0326 안동레이크 — 주말 관측값 비움 + note
    c = courses["kr-golf-0326"]
    m = c["fee"]["market"]
    if m.get("weekend_min") is not None:
        log.append(f"0326 안동레이크 weekend_min {m['weekend_min']} → null")
        m["weekend_min"] = None
    m["note"] = NOTE_0326["ko"]
    market_note(c, "en")["note"] = NOTE_0326["en"]
    market_note(c, "jp")["note"] = NOTE_0326["jp"]
    log.append("0326 note 재작성(KO/EN/JP)")

    # 0022 · 0113 — 9홀×2 문구
    for cid in ("kr-golf-0022", "kr-golf-0113"):
        c = courses[cid]
        market_note(c, None)["note"] = NOTE_9X2["ko"]
        market_note(c, "en")["note"] = NOTE_9X2["en"]
        market_note(c, "jp")["note"] = NOTE_9X2["jp"]
        log.append(f"{cid[-4:]} note 9홀×2 기준으로 정정(KO/EN/JP)")

    # 0132 에덴블루 — 값 되돌림 + note
    c = courses["kr-golf-0132"]
    m = c["fee"]["market"]
    log.append(f"0132 에덴블루 {m.get('weekday_min')}/{m.get('weekend_min')} → 48675/56175")
    m["weekday_min"], m["weekend_min"] = 48675, 56175
    m["note"] = NOTE_0132["ko"]
    market_note(c, "en")["note"] = NOTE_0132["en"]
    market_note(c, "jp")["note"] = NOTE_0132["jp"]

    # 0091 썬힐 — 확인되지 않는 3인 조건 제거
    c = courses["kr-golf-0091"]
    market_note(c, None)["note"] = NOTE_0091["ko"]
    market_note(c, "en")["note"] = NOTE_0091["en"]
    market_note(c, "jp")["note"] = NOTE_0091["jp"]
    log.append("0091 note 3인 내장 조건 제거(KO/EN/JP)")

    # 0255 오창 에딘버러 — 요일 표기
    c = courses["kr-golf-0255"]
    text = c["fee"].get("weekday_text") or ""
    if "월~수" in text:
        c["fee"]["weekday_text"] = text.replace("월~수", "월~목")
        log.append("0255 weekday_text 월~수 → 월~목")

    # 0018 클린밸리 — 공지 목록
    c = courses["kr-golf-0018"]
    c["briefing"]["notices"]["items"] = json.loads(json.dumps(CLEAN_NOTICES))
    en = c.setdefault("i18n", {}).setdefault("en", {}).setdefault("briefing", {}).setdefault("notices", {})
    jp = c.setdefault("i18n", {}).setdefault("jp", {}).setdefault("briefing", {}).setdefault("notices", {})
    en["items"] = [{"title": t, "date": n["date"]} for t, n in zip(CLEAN_NOTICES_EN, CLEAN_NOTICES)]
    jp["items"] = [{"title": t, "date": n["date"]} for t, n in zip(CLEAN_NOTICES_JP, CLEAN_NOTICES)]
    log.append("0018 공지 목록 게시판과 일치(9건, KO/EN/JP)")

    # 0019 보성CC — 6번째 제목
    c = courses["kr-golf-0019"]
    items = c["briefing"]["notices"]["items"]
    for i, it in enumerate(items):
        if it.get("date") == "2026-10-26":
            log.append(f"0019 공지[{i}] {it['title']} → 12월 1박2일 · 1박18홀 골프패키지 이벤트")
            it["title"] = "12월 1박2일 · 1박18홀 골프패키지 이벤트"
            it["url"] = "https://www.bosungcc.co.kr/html/news/news01_view.asp?b_idx=552"
    for lang, title in (("en", "December 1-night/2-day and 1-night/18-hole golf package event"),
                        ("jp", "12月 1泊2日・1泊18ホール ゴルフパッケージイベント")):
        lst = (((c.get("i18n") or {}).get(lang) or {}).get("briefing") or {}).get("notices", {}).get("items") or []
        for i, it in enumerate(lst):
            if it.get("date") == "2026-10-26":
                it["title"] = title

    # 0420 파인리즈 — 공지 정렬 + 최근 공지 요약
    c = courses["kr-golf-0420"]
    nb = c["briefing"]["notices"]
    before = [(i.get("date"), i.get("title")) for i in nb["items"]]
    nb["items"] = sorted(nb["items"], key=lambda x: x.get("date") or "", reverse=True)
    after = [(i.get("date"), i.get("title")) for i in nb["items"]]
    if before != after:
        log.append("0420 공지 목록 게시일 최신순 정렬")
    # 번역 배열은 date 가 없어 정렬이 먹지 않는다 → 화면이 인덱스로 합치므로 제목을 원문 순서에 맞춰 다시 세운다
    en_items = [{"title": t, "date": n["date"]} for t, n in zip(EN_0420, nb["items"])]
    jp_items = [{"title": t, "date": n["date"]} for t, n in zip(JP_0420, nb["items"])]
    c["i18n"]["en"]["briefing"]["notices"]["items"] = en_items
    c["i18n"]["jp"]["briefing"]["notices"]["items"] = jp_items
    c["briefing"]["recent_notice_text"] = RECENT_0420["ko"]
    for lang in ("en", "jp"):
        (((c["i18n"][lang]["briefing"]).setdefault("recent_notice_text", None)))
        c["i18n"][lang]["briefing"]["recent_notice_text"] = RECENT_0420[lang]
    log.append("0420 recent_notice_text 예약실 휴무 내용으로 정정(KO/EN/JP)")

    # 0463 비콘힐스 — 게시일 머리말 제거
    c = courses["kr-golf-0463"]
    c["briefing"]["recent_notice_text"] = RECENT_0463["ko"]
    for lang in ("en", "jp"):
        c["i18n"][lang]["briefing"]["recent_notice_text"] = RECENT_0463[lang]
    log.append("0463 recent_notice_text 게시일 머리말 제거(KO/EN/JP)")

    # 0113 공지 — 다른 구장([양평TPC]) 글 제거
    c = courses["kr-golf-0113"]
    nb = c["briefing"].get("notices") or {}
    items = nb.get("items") or []
    kept = [i for i in items if "양평TPC" not in (i.get("title") or "")]
    if len(kept) != len(items):
        log.append(f"0113 공지에서 양평TPC 글 {len(items) - len(kept)}건 제거")
        nb["items"] = kept
        tags = nb.get("tags") or {}
        for k in list(tags):
            tags[k] = [i for i in tags[k] if "양평TPC" not in (i.get("title") or "")]
            if not tags[k]:
                tags.pop(k)
        for lang in ("en", "jp"):
            lst = (((c.get("i18n") or {}).get(lang) or {}).get("briefing") or {}).get("notices", {})
            if lst and "items" in lst:
                # 남양주CC 공지가 비면 번역 항목도 함께 비운다(원문에 없는 경로는 화면에서 아무 일도 하지 않는다)
                lst["items"] = [] if not kept else [
                    i for i in lst["items"]
                    if "TPC" not in (i.get("title") or "")
                ]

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
