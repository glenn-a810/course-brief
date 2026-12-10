#!/usr/bin/env python3
"""2026-12-11 일일 패치 후처리 — 공식 1차 출처 대조에서 나온 정정.

1) 서경타니(0366)·의령친환경(0375) 공지 목록 EN/JP 배열 길이를 KO와 맞춘다
   (길이가 다르면 localize.ts 가 번역을 통째로 버려 EN/JP 화면에 한국어 제목이 나온다).
2) 세현(0175) — 공식 홈페이지가 열려 있고 실시간 예약창에 12/14~27 일반예약가가 있다.
   수신 패치의 '공개 예약처 주중 125,000·주말 155,000'은 패키지 가격이라 일반예약가로 정정.
3) 순천부영(0023) — 2027년 1월 그린피·1박2일 패키지를 공식 공지에서 옮겨 적는다.
4) 티픽골프장(HTTP 530, 7일째) 값만 checked_at 이 오늘로 올라간 0390·0413·0415 는 날짜를 되돌린다.
5) 아난티남해(0358)·서경타니(0366) 관측값을 비운 사유를 실제 근거(공식가의 2배 초과)로 적는다.

    python3 scripts/polish_daily_patch_2026_12_11.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTICES_366 = {
    "en": ["January 2027 holiday green fees", "January 2027 27-hole course and discounts",
           "January 2027 single-block operation", "December holiday green fees",
           "December green fees", "December single-block operation"],
    "jp": ["2027年1月 祝日グリーンフィー案内", "2027年1月 27ホールコースと割引案内",
           "2027年1月 単部制運営案内", "12月 祝日グリーンフィー案内",
           "12月グリーンフィー案内", "12月 単部制運営案内"],
}
NOTICES_375 = {
    "en": ["December discount rate event", "December booking tee-time chart",
           "2027 annual group team selection"],
    "jp": ["12月割引利用料金イベント案内", "12月予約タイム表案内", "2027年度 年団体チーム選定案内"],
}

SEHYEON_NOTE = {
    "ko": "\n".join([
        "• 12월 14~27일은 공식 실시간 예약창에서 일반예약가 주중 110,000~150,000원, 토·공휴일 170,000~200,000원, 일요일 150,000~180,000원으로 예약을 받고 있어요",
        "• 2026.12.14~2027.01.31 동계 패키지는 4인 1팀 주중 50만 원, 주말·공휴일 62만 원이고 그린피·카트비·식사·커피·그늘집 메뉴 1종이 포함돼요",
        "• 2027년 1월은 단부제로 월~목 110,000원, 금요일 120,000원, 토·공휴일·일요일 150,000원이에요",
        "• 패키지는 인터넷 회원 4인 1팀 기준 상품이고, 일반 예약의 카트비 120,000원·캐디피 150,000원은 따로 받아요",
    ]),
    "en": "\n".join([
        "• For 14–27 December the official live booking window takes regular reservations at KRW 110,000–150,000 on weekdays, KRW 170,000–200,000 on Saturdays and holidays and KRW 150,000–180,000 on Sundays",
        "• The winter package from 2026.12.14 to 2027.01.31 costs 500,000 won per four-player team on weekdays and 620,000 won on weekends and holidays, including green fees, cart fee, a meal, coffee and one snack-bar item",
        "• January 2027 uses single-flight pricing: 110,000 won Monday to Thursday, 120,000 won on Friday and 150,000 won on Saturdays, holidays and Sundays",
        "• The package is for four players booking as website members; regular rounds pay a 120,000 won cart fee and 150,000 won caddie fee separately",
    ]),
    "jp": "\n".join([
        "• 12月14〜27日は公式のリアルタイム予約画面で一般予約価格 平日110,000〜150,000ウォン、土曜・祝日170,000〜200,000ウォン、日曜150,000〜180,000ウォンで予約を受け付けています",
        "• 2026.12.14〜2027.01.31の冬季パッケージは4人1組で平日50万ウォン、週末・祝日62万ウォンで、グリーンフィー・カート代・食事・コーヒー・スナックバーのメニュー1品が含まれます",
        "• 2027年1月は単部制で月〜木110,000ウォン、金曜120,000ウォン、土曜・祝日・日曜150,000ウォンです",
        "• パッケージはインターネット会員の4人1組向け商品で、一般予約のカート代120,000ウォン・キャディフィー150,000ウォンは別途です",
    ]),
}
SEHYEON_MARKET_NOTE = {
    "ko": "공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 요금이에요. 패키지 상품이 섞여 있어 공식 일반예약가와 다를 수 있어요.",
    "en": "The lowest per-person rate among 4-player, 18-hole tee times on public booking channels. Package deals are mixed in, so it can differ from the official regular price.",
    "jp": "公開予約サイトに掲載された4人・18ホールのティータイムのうち、最も安い1人料金です。パッケージ商品が含まれるため、公式の一般予約価格と異なる場合があります。",
}

BUOYOUNG_NOTE = {
    "ko": "\n".join([
        "• 2027년 1월은 주중·주말 단부제로 1부·2부 모두 주중 120,000원(인터넷 회원 115,000원), 토·일 160,000원(인터넷 회원 155,000원)이에요",
        "• 1월 2일(신정)은 주말 요금을 적용해요",
        "• 1박2일 패키지는 4인 내장 필수로 월~금 312,000원, 금~토 362,000원, 토~일 402,000원, 일~월 352,000원이고 36홀 그린피·객실(12평 2인 1실)·조식·카트비가 포함돼요",
        "• 4인 1팀만 예약할 수 있고, 동반자도 인터넷 회원가입이 필요해요(미가입 시 추가요금)",
    ]),
    "en": "\n".join([
        "• January 2027 uses single-flight pricing all day: KRW 120,000 on weekdays (KRW 115,000 for website members) and KRW 160,000 on Saturdays and Sundays (KRW 155,000 for members)",
        "• 2 January (observed holiday) follows weekend rates",
        "• The one-night package requires four players and costs 312,000 won Mon–Fri, 362,000 won Fri–Sat, 402,000 won Sat–Sun and 352,000 won Sun–Mon, including 36 holes of green fees, a room (12 pyeong, two-person), breakfast and the cart fee",
        "• Only four-player teams can book, and every player needs a website membership (a surcharge applies without one)",
    ]),
    "jp": "\n".join([
        "• 2027年1月は平日・週末とも単部制で、1部・2部ともに平日120,000ウォン（インターネット会員115,000ウォン）、土日160,000ウォン（会員155,000ウォン）です",
        "• 1月2日（振替休日）は週末料金を適用します",
        "• 1泊2日パッケージは4人内蔵必須で、月〜金312,000ウォン、金〜土362,000ウォン、土〜日402,000ウォン、日〜月352,000ウォンです。36ホールのグリーンフィー・客室（12坪2人1室）・朝食・カート代が含まれます",
        "• 4人1組のみ予約でき、同行者もインターネット会員登録が必要です（未登録は追加料金）",
    ]),
}
BUOYOUNG_RNT = {
    "ko": "\n".join([
        "2027년 1월 그린피와 이벤트를 올렸어요",
        "• 1월은 단부제로 주중 120,000원(인터넷 회원 115,000원), 토·일 160,000원(인터넷 회원 155,000원)이에요",
        "• 1월 2일(신정)은 주말 요금이고, 1박2일 패키지는 4인 1팀 기준 312,000~402,000원이에요",
    ]),
    "en": "\n".join([
        "January 2027 green fees and events are posted",
        "• January uses single-flight pricing: KRW 120,000 on weekdays (KRW 115,000 for website members) and KRW 160,000 on Saturdays and Sundays (KRW 155,000 for members)",
        "• 2 January follows weekend rates, and the one-night package runs KRW 312,000–402,000 per four-player team",
    ]),
    "jp": "\n".join([
        "2027年1月のグリーンフィーとイベントを掲載しました",
        "• 1月は単部制で平日120,000ウォン（インターネット会員115,000ウォン）、土日160,000ウォン（会員155,000ウォン）です",
        "• 1月2日は週末料金で、1泊2日パッケージは4人1組で312,000〜402,000ウォンです",
    ]),
}

MARKET_REASON = {
    "kr-golf-0358": {
        "ko": "공개 예약처에 18홀 티타임이 공식 그린피(주중 180,000원)의 두 배가 넘는 값만 올라와 있어 시세에서 뺐어요. 공식 그린피는 1인 18홀 기준 주중 180,000원, 주말·공휴일 240,000원이에요.",
        "en": "Only 18-hole tee times priced at more than twice the official weekday fee (KRW 180,000) were listed on public booking channels, so they are left out of the market figure. The official green fee is KRW 180,000 per person for 18 holes on weekdays and KRW 240,000 at weekends and on public holidays.",
        "jp": "公開予約サイトには公式グリーンフィー（平日180,000ウォン）の2倍を超える18ホールのティータイムしか掲載されていなかったため、相場から外しました。公式グリーンフィーは1人18ホール基準で平日180,000ウォン、週末・祝日240,000ウォンです。",
    },
    "kr-golf-0366": {
        "ko": "공개 예약처 값이 공식 12월 그린피(주중 120,000원)의 두 배가 넘어 시세에서 뺐어요. 12월 공식 그린피는 1인 18홀 기준 주중 120,000원, 주말·공휴일 160,000원이에요.",
        "en": "Public booking prices were more than twice the official December green fee (KRW 120,000 on weekdays), so they are left out of the market figure. The official December green fee is KRW 120,000 per person for 18 holes on weekdays and KRW 160,000 at weekends and on public holidays.",
        "jp": "公開予約サイトの価格が公式12月グリーンフィー（平日120,000ウォン）の2倍を超えていたため、相場から外しました。12月の公式グリーンフィーは1人18ホール基準で平日120,000ウォン、週末・祝日160,000ウォンです。",
    },
}

PARKVALLEY = {
    "ko": {
        "weekday_text": "189,000원(정상가) — 12월 49,000~89,000원",
        "weekend_text": "249,000원(정상가) — 12월 토 69,000~119,000원·일 69,000~109,000원",
        "basis": "1인·18홀 비회원. 공식 정상가는 189,000원/249,000원이고, 12월은 날짜·시간대별 탄력 그린피를 적용해요. 원주·횡성 주민은 8,000원 할인(최저 105,000원)이에요.",
        "bullet": "• 12월은 날짜·시간대별 탄력 그린피로 주중 49,000~89,000원, 토요일 69,000~119,000원, 일요일 69,000~109,000원이에요(햄팩·과자·음료 포함)",
    },
    "en": {
        "weekday_text": "KRW 189,000 (standard) — KRW 49,000–89,000 in December",
        "weekend_text": "KRW 249,000 (standard) — December: Sat KRW 69,000–119,000, Sun KRW 69,000–109,000",
        "basis": "Per person, 18 holes, non-member. The standard rate is KRW 189,000 on weekdays and KRW 249,000 at weekends; December uses a flexible rate by date and tee time. Wonju and Hoengseong residents get KRW 8,000 off (minimum KRW 105,000).",
        "bullet": "• December uses a flexible green fee by date and tee time: KRW 49,000–89,000 on weekdays, KRW 69,000–119,000 on Saturdays and KRW 69,000–109,000 on Sundays, including a hamper with snacks and drinks",
    },
    "jp": {
        "weekday_text": "189,000ウォン（正規料金）— 12月は49,000〜89,000ウォン",
        "weekend_text": "249,000ウォン（正規料金）— 12月は土曜69,000〜119,000ウォン・日曜69,000〜109,000ウォン",
        "basis": "1人18ホール・ビジター。正規料金は平日189,000ウォン・週末249,000ウォンで、12月は日付・時間帯別の変動グリーンフィーを適用します。原州・横城の住民は8,000ウォン割引（最低105,000ウォン）です。",
        "bullet": "• 12月は日付・時間帯別の変動グリーンフィーで、平日49,000〜89,000ウォン、土曜69,000〜119,000ウォン、日曜69,000〜109,000ウォンです（ハムパック・菓子・飲み物込み）",
    },
}

TEEPICK_REVERT = {
    # course_id: (fee.as_of, market.checked_at, meta.normalized_at)
    "kr-golf-0390": ("2026-12-10", "2026-12-10", "2026-12-10T05:45:00+09:00"),
    "kr-golf-0413": ("2026-12-09", "2026-12-05", "2026-12-09T05:45:00+09:00"),
    "kr-golf-0415": ("2026-11-30", "2026-12-05", "2026-12-08T05:56:00+09:00"),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    data = json.load(open(SOURCE))
    idx = {c["course_id"]: c for c in data["courses"]}
    changes: list[str] = []

    # 1) 공지 목록 EN/JP 배열 길이
    for cid, table in (("kr-golf-0366", NOTICES_366), ("kr-golf-0375", NOTICES_375)):
        c = idx[cid]
        ko_items = c["briefing"]["notices"]["items"]
        for lang, titles in table.items():
            items = c["i18n"][lang]["briefing"]["notices"]["items"]
            assert len(titles) == len(ko_items), (cid, lang, len(titles), len(ko_items))
            merged = []
            for i, title in enumerate(titles):
                item = dict(items[i]) if i < len(items) else {}
                item["title"] = title
                merged.append(item)
            c["i18n"][lang]["briefing"]["notices"]["items"] = merged
            changes.append(f"{cid} i18n.{lang}.notices {len(merged)}건 제목 보완")

    # 2) 세현 0175
    c = idx["kr-golf-0175"]
    c["fee"]["note"] = SEHYEON_NOTE["ko"]
    c["fee"]["checked_at"] = "2026-12-11"
    c["fee"]["market"]["note"] = SEHYEON_MARKET_NOTE["ko"]
    c["i18n"]["en"]["fee"]["note"] = SEHYEON_NOTE["en"]
    c["i18n"]["jp"]["fee"]["note"] = SEHYEON_NOTE["jp"]
    c["i18n"]["en"]["fee"]["market"]["note"] = SEHYEON_MARKET_NOTE["en"]
    c["i18n"]["jp"]["fee"]["market"]["note"] = SEHYEON_MARKET_NOTE["jp"]
    srcs = c["fee"].setdefault("sources", [])
    entry = {"source": "공식 실시간 예약(브라우저 확인)", "url": "https://www.sehyeoncc.com/reservation/reservation.asp", "checked_at": "2026-12-11"}
    if entry["url"] not in {s.get("url") for s in srcs}:
        srcs.append(entry)
    changes.append("0175 세현 12/14~27 일반예약가·패키지 구분 정정")

    # 3) 순천부영 0023
    c = idx["kr-golf-0023"]
    c["fee"]["january_2027"] = {
        "weekday": 120000,
        "weekend": 160000,
        "weekday_text": "1부·2부 주중 120,000원 (인터넷 회원 115,000원)",
        "weekend_text": "1부·2부 토·일 160,000원 (인터넷 회원 155,000원)",
        "basis": "1인·18홀 기준(2027.01.01~01.31, 단부제). 1월 2일(신정)은 주말 요금",
        "as_of": "2026-12-09(공식 1월 그린피 공지)",
        "source_url": "https://www.scbooyoungcc.co.kr/board/IE1_information_event/list.asp",
    }
    c["fee"]["note"] = BUOYOUNG_NOTE["ko"]
    c["fee"]["source_url"] = "https://www.scbooyoungcc.co.kr/board/IE1_information_event/list.asp"
    c["fee"]["checked_at"] = "2026-12-11"
    c["briefing"]["recent_notice_text"] = BUOYOUNG_RNT["ko"]
    c["i18n"]["en"]["fee"]["note"] = BUOYOUNG_NOTE["en"]
    c["i18n"]["jp"]["fee"]["note"] = BUOYOUNG_NOTE["jp"]
    c["i18n"]["en"]["briefing"]["recent_notice_text"] = BUOYOUNG_RNT["en"]
    c["i18n"]["jp"]["briefing"]["recent_notice_text"] = BUOYOUNG_RNT["jp"]
    changes.append("0023 순천부영 2027년 1월 그린피·1박2일 패키지 추가")

    # 4) 티픽 530 — 날짜 되돌리기
    for cid, (as_of, checked, normalized) in TEEPICK_REVERT.items():
        c = idx[cid]
        c["fee"]["as_of"] = as_of
        c["fee"]["market"]["checked_at"] = checked
        # 패치가 남긴 '오늘 반영' 흔적도 되돌린다 — 바뀐 내용이 없기 때문
        c["meta"]["normalized_at"] = normalized
        c["meta"].pop("daily_patch_2026_12_11", None)
        changes.append(f"{cid} market.checked_at → {checked} (티픽 530, 오늘 확인 아님)")

    # 5) 관측값을 비운 사유 정정
    for cid, table in MARKET_REASON.items():
        c = idx[cid]
        c["fee"]["market"]["note"] = table["ko"]
        c["i18n"]["en"]["fee"]["market"]["note"] = table["en"]
        c["i18n"]["jp"]["fee"]["market"]["note"] = table["jp"]
        changes.append(f"{cid} 관측 최저가 비움 사유 정정")

    # 6) 파크밸리 0438 — 공식 정상가와 12월 탄력 요금 병기
    c = idx["kr-golf-0438"]
    f = c["fee"]
    f["weekday_text"] = PARKVALLEY["ko"]["weekday_text"]
    f["weekend_text"] = PARKVALLEY["ko"]["weekend_text"]
    f["basis"] = PARKVALLEY["ko"]["basis"]
    note = f.get("note") or ""
    if PARKVALLEY["ko"]["bullet"] not in note:
        lines = note.split("\n") if note else []
        lines.insert(0, PARKVALLEY["ko"]["bullet"])
        f["note"] = "\n".join(lines)
    f["source_url"] = "https://www.parkvalley.co.kr/Board/View.aspx?cfgid=notice&post=579"
    for lang in ("en", "jp"):
        lf = c["i18n"][lang]["fee"]
        lf["weekday_text"] = PARKVALLEY[lang]["weekday_text"]
        lf["weekend_text"] = PARKVALLEY[lang]["weekend_text"]
        lf["basis"] = PARKVALLEY[lang]["basis"]
        lnote = lf.get("note") or ""
        if PARKVALLEY[lang]["bullet"] not in lnote:
            llines = lnote.split("\n") if lnote else []
            llines.insert(0, PARKVALLEY[lang]["bullet"])
            lf["note"] = "\n".join(llines)
    changes.append("0438 파크밸리 정상가와 12월 탄력 그린피 병기")

    for line in changes:
        print(" -", line)
    print("변경", len(changes), "건", "— 적용" if a.apply else "— 미리보기")
    if a.apply:
        with open(SOURCE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print("저장:", SOURCE)


if __name__ == "__main__":
    main()
