#!/usr/bin/env python3
"""CourseBrief 2026-12-10 일일 패치 검수 후처리.

1) 세현(0175) — 공식 '1월 예약일정 및 그린피' 공지(2026.11.23)로 대표 그린피 정정
   (월~목 110,000 / 금 120,000 / 토·공휴일·일 150,000, 단부제). 동계 패키지 문구도
   공지 원문 범위로 정리(근거 없는 3인 추가금 문구 제거, '스타트하우스'→'그늘집').
2) 벨라스톤(0475) — 공식 '2027년 1월 그린피 안내'(2026.11.25, 이벤트 요금)로 대표 그린피 정정.
3) 파크밸리(0438) — 예약 캘린더에서 확인한 1/1~1/3 미오픈 사실을 알림 상세에 반영.
4) 세종레이캐슬(0085)·보령베이스(0279) — 알림 카드와 '공지 요약'이 같은 내용을 두 번 말하던 중복 제거.
5) 대표 텍스트의 가시 ISO 날짜(YYYY-MM-DD)를 점 표기로 정리.
6) EN/JP 공지 제목이 비어 한국어가 그대로 노출되던 구장의 공지 번역 채움.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "source" / "golf_courses_all_v29.json"

data = json.loads(SRC.read_text(encoding="utf-8"))
courses = {c["course_id"]: c for c in data["courses"]}


def fee(cid: str) -> dict:
    return courses[cid]["fee"]


def brief(cid: str) -> dict:
    return courses[cid]["briefing"]


def i18n(cid: str, lang: str) -> dict:
    return courses[cid].setdefault("i18n", {}).setdefault(lang, {})


def set_fee_text(cid: str, key: str, ko: str, en: str, jp: str) -> None:
    fee(cid)[key] = ko
    i18n(cid, "en").setdefault("fee", {})[key] = en
    i18n(cid, "jp").setdefault("fee", {})[key] = jp


# ---------------------------------------------------------------- 1) 세현 0175
cid = "kr-golf-0175"
f = fee(cid)
f["weekday"] = 130000
f["weekend"] = 230000
f["as_of"] = "2026-12-10"
f["source_url"] = "https://www.sehyeoncc.com/board/view.asp?type=1&idx=192"
f["checked_at"] = "2026-12-10"
set_fee_text(
    cid,
    "weekday_text",
    "130,000원~150,000원 (12월 1부, 월~금)",
    "KRW 130,000–150,000 (December first round, Monday–Friday)",
    "130,000〜150,000ウォン（12月1部、月〜金）",
)
set_fee_text(
    cid,
    "weekend_text",
    "230,000원~250,000원 (12월 1부, 토·공휴일) / 220,000원~240,000원 (일요일)",
    "KRW 230,000–250,000 (December first round, Saturdays and holidays) / KRW 220,000–240,000 (Sundays)",
    "230,000〜250,000ウォン（12月1部、土・祝日）／220,000〜240,000ウォン（日曜）",
)
set_fee_text(
    cid,
    "basis",
    "• 1인·18홀 기준이에요(2026년 12월 예약일정 및 그린피 공지, 2026.11.08)\n"
    "• 12월 1~13일 1부는 월요일 130,000~140,000원, 화요일 140,000~150,000원, 수~금 150,000~160,000원, 토·공휴일 230,000~250,000원, 일요일 220,000~240,000원이에요\n"
    "• 2부는 요일별로 1부와 비슷하거나 조금 높고, 시간대별 금액은 실시간 예약창에서 확인할 수 있어요",
    "• Per person, 18 holes (December 2026 booking schedule and green fee notice, 8 November 2026)\n"
    "• For the first round of 1–13 December the fee runs 130,000–140,000 won on Mondays, 140,000–150,000 won on Tuesdays, 150,000–160,000 won Wednesday to Friday, 230,000–250,000 won on Saturdays and holidays and 220,000–240,000 won on Sundays\n"
    "• The second round is similar or slightly higher by day, and the live booking window shows the amount for each tee time",
    "• 1人・18ホール基準です（2026年12月の予約日程・グリーンフィー案内、2026.11.08）\n"
    "• 12月1〜13日の1部は月曜130,000〜140,000ウォン、火曜140,000〜150,000ウォン、水〜金150,000〜160,000ウォン、土・祝日230,000〜250,000ウォン、日曜220,000〜240,000ウォンです\n"
    "• 2部は曜日ごとに1部と同程度か少し高く、時間帯別の金額はリアルタイム予約画面で確認できます",
)
set_fee_text(
    cid,
    "note",
    "• 12월 14~27일 그린피는 아직 게시되지 않았어요\n"
    "• 2026.12.14~2027.01.31 동계 패키지는 4인 1팀 주중 50만 원, 주말·공휴일 62만 원이고 그린피·카트비·식사·커피·그늘집 메뉴 1종이 포함돼요\n"
    "• 2027년 1월은 단부제로 월~목 110,000원, 금요일 120,000원, 토·공휴일·일요일 150,000원이에요(2026.11.23 공지)\n"
    "• 패키지는 인터넷 회원 4인 1팀 기준 상품이고, 일반 예약의 카트비 120,000원·캐디피 150,000원은 따로 받아요",
    "• Green fees for 14–27 December are not posted yet\n"
    "• The winter package from 2026.12.14 to 2027.01.31 is KRW 500,000 per four-player team on weekdays and KRW 620,000 on weekends and holidays, and includes green fees, the cart, a meal, coffee and one snack-house menu item\n"
    "• January 2027 runs a single-tee period at KRW 110,000 Monday–Thursday, KRW 120,000 on Fridays and KRW 150,000 on Saturdays, Sundays and holidays (notice of 23 November 2026)\n"
    "• The package is for internet-member four-player teams; on regular bookings the cart (KRW 120,000) and caddie (KRW 150,000) are charged separately",
    "• 12月14〜27日のグリーンフィーはまだ掲載されていません\n"
    "• 2026.12.14〜2027.01.31の冬季パッケージは4人1組で平日50万ウォン、週末・祝日62万ウォンで、グリーンフィー・カート代・食事・コーヒー・売店メニュー1品が含まれます\n"
    "• 2027年1月は単部制で月〜木110,000ウォン、金曜120,000ウォン、土・祝日・日曜150,000ウォンです（2026.11.23のお知らせ）\n"
    "• パッケージはインターネット会員の4人1組向け商品で、通常予約ではカート代120,000ウォン・キャディ代150,000ウォンを別途いただきます",
)
f["january_2027"] = {
    "weekday": 110000,
    "weekend": 150000,
    "weekday_text": "월~목 110,000원 / 금 120,000원 (단부제)",
    "weekend_text": "토·공휴일·일 150,000원 (단부제)",
    "basis": "1인·18홀 기준(2027.01.01~01.31). 실시간 예약창에서 세부 금액 확인",
    "as_of": "2026.11.23(공식 1월 그린피 공지)",
    "source_url": "https://www.sehyeoncc.com/board/view.asp?type=1&idx=194",
}

# ---------------------------------------------------------------- 2) 벨라스톤 0475
cid = "kr-golf-0475"
f = fee(cid)
f["weekday"] = 60000
f["weekend"] = 90000
f["as_of"] = "2026-12-10"
f["checked_at"] = "2026-12-10"
f["source_url"] = "http://www.bellastonecc.com/stone/board/boardDetail?boardCode=NOTICE&boardPostSeq=2382"
f["tax_included"] = None
set_fee_text(
    cid,
    "weekday_text",
    "60,000원~70,000원 (12월·1월 이벤트, 월~금)",
    "KRW 60,000–70,000 (December and January event, Monday–Friday)",
    "60,000〜70,000ウォン（12月・1月イベント、月〜金）",
)
set_fee_text(
    cid,
    "weekend_text",
    "90,000원~100,000원 (12월·1월 이벤트, 토·공휴일) / 80,000원~90,000원 (일요일)",
    "KRW 90,000–100,000 (December and January event, Saturdays and holidays) / KRW 80,000–90,000 (Sundays)",
    "90,000〜100,000ウォン（12月・1月イベント、土・祝日）／80,000〜90,000ウォン（日曜）",
)
set_fee_text(
    cid,
    "basis",
    "• 1인·18홀 기준이에요(2026년 12월·2027년 1월 이벤트 요금, 2026.10.28·11.25 공지)\n"
    "• 12월 7~31일과 1월 1~31일 모두 같은 이벤트 요금표를 적용해요\n"
    "• 홈페이지 예약 고객에게만 적용하는 요금이라 그린피와 식사 1식이 포함돼요\n"
    "• 단부제로 9:30~10:20은 주중 60,000원·토·공휴일 90,000원·일요일 80,000원, 10:30~11:50은 주중 70,000원·토·공휴일 100,000원·일요일 90,000원이에요",
    "• Per person, 18 holes (December 2026 and January 2027 event rates, notices of 28 October and 25 November 2026)\n"
    "• The same event rate sheet applies from 7 to 31 December and from 1 to 31 January\n"
    "• The rate applies only to bookings made on the club's website and includes green fees and one meal\n"
    "• With single tee times, 09:30–10:20 costs KRW 60,000 on weekdays, KRW 90,000 on Saturdays and holidays and KRW 80,000 on Sundays, and 10:30–11:50 costs KRW 70,000, KRW 100,000 and KRW 90,000",
    "• 1人・18ホール基準です（2026年12月・2027年1月イベント料金、2026.10.28・11.25のお知らせ）\n"
    "• 12月7〜31日と1月1〜31日は同じイベント料金表を適用します\n"
    "• ホームページ予約のお客様限定の料金で、グリーンフィーと食事1食が含まれます\n"
    "• 単部制で、9:30〜10:20は平日60,000ウォン・土祝日90,000ウォン・日曜80,000ウォン、10:30〜11:50は平日70,000ウォン・土祝日100,000ウォン・日曜90,000ウォンです",
)
set_fee_text(
    cid,
    "note",
    "• 이 요금은 홈페이지 예약에만 적용되고 다른 예약 채널에는 적용되지 않아요\n"
    "• 1월 1일(금) 신정은 공휴일 요금을 받고, 주중 요금은 월~금에 적용해요\n"
    "• 인터넷 회원가입이 필요해요\n"
    "• 카트비는 1인 25,000원이고 캐디피는 따로예요\n"
    "• 2~3인으로도 플레이할 수 있고, 이때는 캐디 1팀 160,000원을 결제해요(그 밖의 추가요금은 없어요)",
    "• The rate applies only to bookings made on the club's website, not to other booking channels\n"
    "• 1 January (Friday) is charged at the holiday rate, and the weekday rate covers Monday to Friday\n"
    "• An internet membership is required\n"
    "• The cart costs KRW 25,000 per person and the caddie fee is separate\n"
    "• Two or three players can play; in that case KRW 160,000 is paid for one caddie per team, with no other surcharge",
    "• この料金はホームページ予約にのみ適用され、他の予約チャネルには適用されません\n"
    "• 1月1日（金）は祝日料金で、平日料金は月〜金に適用されます\n"
    "• インターネット会員登録が必要です\n"
    "• カート代は1人25,000ウォン、キャディ代は別途です\n"
    "• 2〜3人でもプレーでき、その場合はキャディ1組160,000ウォンを支払います（その他の追加料金はありません）",
)
f["cart"] = {
    "value": 100000,
    "text": "1인 25,000원(4인 1대 100,000원)",
    "note": "1월 이벤트 요금 이용 시 1인 25,000원",
}
i18n(cid, "en").setdefault("fee", {})["cart"] = {
    "text": "KRW 25,000 per person (KRW 100,000 per cart for four)",
    "note": "KRW 25,000 per person with the January event rate",
}
i18n(cid, "jp").setdefault("fee", {})["cart"] = {
    "text": "1人25,000ウォン（4人1台100,000ウォン）",
    "note": "1月イベント料金利用時は1人25,000ウォン",
}
f["caddie"] = {
    "value": 150000,
    "text": "150,000원/팀",
    "none": False,
    "note": "2~3인 플레이 시 1팀 160,000원",
}
i18n(cid, "en").setdefault("fee", {})["caddie"] = {
    "text": "KRW 150,000 per team",
    "note": "KRW 160,000 per team for two or three players",
}
i18n(cid, "jp").setdefault("fee", {})["caddie"] = {
    "text": "150,000ウォン／組",
    "note": "2〜3人プレー時は1組160,000ウォン",
}

ops = courses[cid]["ops"]
ops["two_player"] = {
    "value": "2인 플레이가 가능해요 — 1월 이벤트 요금으로 이용할 때 캐디 1팀 160,000원을 결제해요",
    "evidence": [
        "2~3인 플레이 가능 (캐디 1팀 16만원 결제 조건) — 이벤트 요금(그린피+식사)과 카트료(1인 2.5만원)는 이용 인원만큼 결제",
    ],
    "source_url": "http://www.bellastonecc.com/stone/board/boardDetail?boardCode=NOTICE&boardPostSeq=2382",
    "source_type": "official_notice",
    "confidence": "high",
    "value_from": "daily_2026-12-10",
    "checked_at": "2026-12-10",
}
ops["three_player"] = {
    "value": "3인 플레이가 가능해요 — 1월 이벤트 요금으로 이용할 때 캐디 1팀 160,000원을 결제해요",
    "evidence": [
        "2~3인 플레이 가능 (캐디 1팀 16만원 결제 조건) — 이벤트 요금(그린피+식사)과 카트료(1인 2.5만원)는 이용 인원만큼 결제",
    ],
    "source_url": "http://www.bellastonecc.com/stone/board/boardDetail?boardCode=NOTICE&boardPostSeq=2382",
    "source_type": "official_notice",
    "confidence": "high",
    "value_from": "daily_2026-12-10",
    "checked_at": "2026-12-10",
}
i18n(cid, "en").setdefault("ops", {})["two_player"] = {
    "value": "Two players can play; with the January event rate, KRW 160,000 is paid for one caddie per team",
}
i18n(cid, "en").setdefault("ops", {})["three_player"] = {
    "value": "Three players can play; with the January event rate, KRW 160,000 is paid for one caddie per team",
}
i18n(cid, "jp").setdefault("ops", {})["two_player"] = {
    "value": "2人でプレーできます。1月イベント料金の場合はキャディ1組160,000ウォンを支払います",
}
i18n(cid, "jp").setdefault("ops", {})["three_player"] = {
    "value": "3人でプレーできます。1月イベント料金の場合はキャディ1組160,000ウォンを支払います",
}

# ---------------------------------------------------------------- 3) 파크밸리 0438
cid = "kr-golf-0438"
al = brief(cid)["alert"]
al["detail"] = (
    "예약 캘린더에 2027년 1월 4일부터 14일까지 휴장으로 표시돼 있어요. "
    "1월 1일부터 3일까지도 예약이 열려 있지 않고, 1월 15일 이후 날짜도 아직 열리지 않았어요."
)
i18n(cid, "en")["briefing"]["alert"]["detail"] = (
    "The booking calendar marks January 4 to 14, 2027 as closed. "
    "January 1 to 3 are not open for booking either, and dates after January 15 are not open yet."
)
i18n(cid, "jp")["briefing"]["alert"]["detail"] = (
    "予約カレンダーに2027年1月4日から14日まで休業と表示されています。"
    "1月1日から3日も予約できず、1月15日以降もまだ予約できません。"
)

# ------------------------------------- 4) 알림 카드와 '공지 요약' 중복 (0085·0279)
for cid in ("kr-golf-0085", "kr-golf-0279"):
    brief(cid)["recent_notice_text"] = None
    for lang in ("en", "jp"):
        b = i18n(cid, lang).get("briefing") or {}
        b.pop("recent_notice_text", None)
        i18n(cid, lang)["briefing"] = b

# ------------------------------------- 5) 대표 텍스트의 가시 ISO 날짜 정리
ISO = re.compile(r"(20\d{2})-(\d{2})-(\d{2})")
for c in data["courses"]:
    fx = c.get("fee") or {}
    for key in ("cart", "caddie"):
        blk = fx.get(key)
        if isinstance(blk, dict) and isinstance(blk.get("text"), str):
            blk["text"] = ISO.sub(r"\1.\2.\3", blk["text"])
    for lang in ("en", "jp"):
        blk = ((((c.get("i18n") or {}).get(lang) or {}).get("fee")) or {})
        for key in ("cart", "caddie"):
            sub = blk.get(key)
            if isinstance(sub, dict) and isinstance(sub.get("text"), str):
                sub["text"] = ISO.sub(r"\1.\2.\3", sub["text"])

# ------------------------------------- 6) EN/JP 공지 제목 채우기
T = {
    "2027년 동계휴장 안내": ("2027 winter closure notice", "2027年 冬季休場のご案内"),
    "델피노 동계 운영 안내": ("Delpino winter operation notice", "デルピノ冬季営業のご案内"),
    "델피노 12월 운영 안내": ("Delpino December operation notice", "デルピノ12月営業のご案内"),
    "동계 휴장 안내": ("Winter closure notice", "冬季休場のご案内"),
    "12월 올인원 패키지 안내": ("December all-in-one package", "12月オールインワンパッケージのご案内"),
    "12월 1박2일 몽땅 패키지 안내": ("December two-day all-inclusive package", "12月1泊2日まるごとパッケージのご案内"),
    "12월 그린피 할인 이벤트(12/14~31)": ("December green fee discount event (14–31 December)", "12月グリーンフィー割引イベント（12/14〜31）"),
    "12월 그린피 할인 이벤트(12/1~13)": ("December green fee discount event (1–13 December)", "12月グリーンフィー割引イベント（12/1〜13）"),
    "12월 그린피 안내": ("December green fee notice", "12月グリーンフィーのご案内"),
    "2027년 연단체 추가모집 안내": ("2027 annual group bookings: additional recruitment", "2027年 年間団体 追加募集のご案内"),
    "11월 그린피 안내": ("November green fee notice", "11月グリーンフィーのご案内"),
    "11/9~폐장일 일반 주중 80,000·주말 130,000(동계 인하)": (
        "From 9 November until closing: general rate KRW 80,000 on weekdays and KRW 130,000 at weekends (winter reduction)",
        "11/9〜閉場日まで一般料金は平日80,000・週末130,000ウォン（冬季値下げ）",
    ),
    "2026 운영 3/20~12/5, 이후 겨울 휴장(기상에 따라 변동)": (
        "2026 season 20 March–5 December, then winter closure (subject to weather)",
        "2026年営業3/20〜12/5、以降は冬季休場（天候により変動）",
    ),
    "2026 운영 3/20~12/13, 이후 겨울 휴장(기상에 따라 변동)": (
        "2026 season 20 March–13 December, then winter closure (subject to weather)",
        "2026年営業3/20〜12/13、以降は冬季休場（天候により変動）",
    ),
    "관제 시스템 적용 주차장 요금 및 이용 안내": (
        "Parking fees and use under the new control system",
        "管制システム導入に伴う駐車場料金・利用案内",
    ),
    "용평CC 동계휴장 2026.11.16 ~ 2027.03.31 (2026 시즌 영업 종료 11/15)": (
        "Yongpyong CC winter closure 2026.11.16–2027.03.31 (2026 season ended 15 November)",
        "龍平CC 冬季休場2026.11.16〜2027.03.31（2026シーズンは11/15終了）",
    ),
    "골프예약센터 동계 운영 2026.11.30~2027.03.14, 평일 09:00~15:00, 토·공휴일·일요일 미운영": (
        "Golf booking centre winter hours 2026.11.30–2027.03.14, weekdays 09:00–15:00, closed Saturdays, holidays and Sundays",
        "ゴルフ予約センター冬季営業2026.11.30〜2027.03.14、平日09:00〜15:00、土・祝日・日曜は休み",
    ),
    "용평9 동계휴장 2026.11.16 ~ 2027.03.31": (
        "Yongpyong 9 winter closure 2026.11.16–2027.03.31",
        "龍平9 冬季休場2026.11.16〜2027.03.31",
    ),
    "버치힐CC 동계휴장 2026.11.30 ~ 2027.03.18": (
        "Birch Hill CC winter closure 2026.11.30–2027.03.18",
        "バーチヒルCC 冬季休場2026.11.30〜2027.03.18",
    ),
    "2026 영업 3/6~12/6, 겨울 휴장 12/7~": (
        "2026 season 6 March–6 December, winter closure from 7 December",
        "2026年営業3/6〜12/6、12/7から冬季休場",
    ),
    "12월 이용요금 안내": ("December fee notice", "12月利用料金のご案内"),
    "[공지] 12월 그린피 안내": ("[Notice] December green fees", "【お知らせ】12月グリーンフィー"),
    "소노 CC 마운틴 2026년 미운영 안내": (
        "Sono CC Mountain: no operation in 2026",
        "ソノCCマウンテン 2026年は営業しません",
    ),
    "소노펠리체 CC 비발디파크 12월 운영 안내": (
        "Sono Felice CC Vivaldi Park: December operation",
        "ソノフェリーチェCCビバルディパーク 12月営業のご案内",
    ),
    "소노펠리체 CC 비발디파크 이스트&웨스트 12월 일괄 오픈 안내": (
        "Sono Felice CC Vivaldi Park: East & West December opening schedule",
        "ソノフェリーチェCCビバルディパーク イースト＆ウェスト 12月一括オープンのご案内",
    ),
    "2027년 1월 그린피 안내": ("January 2027 green fee notice", "2027年1月グリーンフィーのご案内"),
    "웰리힐리CC 동계 휴장 안내": ("Welli Hilli CC winter closure", "ウェリヒリCC 冬季休場のご案内"),
    "1월 그린피 안내": ("January green fee notice", "1月グリーンフィーのご案内"),
    "12월 15~31일 그린피 안내": ("Green fees for 15–31 December", "12月15〜31日のグリーンフィー"),
    "12월 1~14일 그린피 안내": ("Green fees for 1–14 December", "12月1〜14日のグリーンフィー"),
    "N골프 1억원 홀인원챌린지 4차": (
        "N Golf KRW 100 million hole-in-one challenge, round 4",
        "Nゴルフ1億ウォンホールインワンチャレンジ第4回",
    ),
    "매일 셀렉스배 제31회 한국 시니어오픈": (
        "31st Korea Senior Open, Maeil Sèlec Cup",
        "毎日セレックス杯 第31回韓国シニアオープン",
    ),
    "WINTER SPECIAL 2인 플레이 OPEN": (
        "Winter special: two-player play now open",
        "ウィンタースペシャル 2人プレー受付開始",
    ),
    "2026년도 12월 패키지 이용 요금(12/01~12/13)": (
        "December 2026 package rates (1–13 December)",
        "2026年12月パッケージ利用料金（12/01〜12/13）",
    ),
    "2026년도 12월 패키지 이용 요금(12/14~12/31)": (
        "December 2026 package rates (14–31 December)",
        "2026年12月パッケージ利用料金（12/14〜12/31）",
    ),
    "2026년도 12월 이용요금(12/1-13)": (
        "December 2026 fees (1–13 December)",
        "2026年12月利用料金（12/1〜13）",
    ),
    "2026년도 12월 이용요금(12/14-31)": (
        "December 2026 fees (14–31 December)",
        "2026年12月利用料金（12/14〜31）",
    ),
    "군산CC 연단체 모집 안내": ("Gunsan CC annual group bookings", "群山CC 年間団体募集のご案内"),
    "2026년 12월 1일~13일 이용 요금 안내": (
        "Fees for 1–13 December 2026",
        "2026年12月1日〜13日 利用料金のご案内",
    ),
    "2027년 김제스파힐스CC 연단체 모집안내": (
        "2027 Gimje Spa Hills CC annual group bookings",
        "2027年 金堤スパヒルズCC 年間団体募集のご案内",
    ),
    "2026년 11월 이용 요금 안내": ("November 2026 fee notice", "2026年11月利用料金のご案内"),
    "김제 스파힐스CC 홀인원 이벤트 시행": (
        "Gimje Spa Hills CC hole-in-one event",
        "金堤スパヒルズCC ホールインワンイベント開催",
    ),
    "26년 12월 운영 안내사항": ("December 2026 operation notice", "2026年12月営業のご案内"),
    "연단체 드래곤_2027년 연단체 모집안내": (
        "Dragon course: 2027 annual group bookings",
        "ドラゴンコース 2027年 年間団体募集のご案内",
    ),
    "이달의 그린피 12월 패키지 안내": ("This month's green fees: December packages", "今月のグリーンフィー 12月パッケージ"),
    "이달의 그린피 12월 그린피 안내": ("This month's green fees: December rates", "今月のグリーンフィー 12月料金"),
    "이달의 그린피 11월 패키지 안내": ("This month's green fees: November packages", "今月のグリーンフィー 11月パッケージ"),
    "이달의 그린피 11월 그린피 안내": ("This month's green fees: November rates", "今月のグリーンフィー 11月料金"),
    "26/27 동계시즌 개장안내": ("2026–27 winter season opening", "26/27冬季シーズン開場のご案内"),
    "동계 첫 제설 안내": ("First snow clearing of the winter", "冬季最初の除雪のお知らせ"),
    "시즌락커판매 실시": ("Season lockers on sale", "シーズンロッカー販売開始"),
    "동계 국민호텔 추가 예약안내": ("Winter: extra rooms at Kukmin Hotel", "冬季 国民ホテル追加予約のご案内"),
    "동계 가족호텔 추가 예약안내": ("Winter: extra rooms at Family Hotel", "冬季 ファミリーホテル追加予約のご案内"),
    "골드 시즌권 상품판매 안내": ("Gold season passes on sale", "ゴールドシーズン券販売のご案内"),
    "프리미엄 멤버쉽 상품 판매 안내": ("Premium membership products on sale", "プレミアムメンバーシップ商品販売のご案内"),
    "실내 셀프바비큐 예약 안내": ("Indoor self-BBQ reservations", "室内セルフバーベキュー予約のご案内"),
    "관광곤도라 주말예약제 안내": ("Tourist gondola: weekend reservation system", "観光ゴンドラ 週末予約制のご案内"),
    "시즌패스 2차 특가판매 안내": ("Season pass second special sale", "シーズンパス第2弾特価販売のご案内"),
    "야외 공연 신청안내": ("Outdoor performance applications", "野外公演申込のご案内"),
    "예약은 온라인과 전화로 받아요": ("Bookings by phone and online", "予約はオンラインと電話で承ります"),
    "동계 특별할인 이벤트(12월1일부터))": (
        "Winter special discount event (from 1 December)",
        "冬季特別割引イベント（12月1日から）",
    ),
    "클럽하우스 식당 3+1 이벤트": ("Clubhouse restaurant 3+1 event", "クラブハウス食堂 3+1イベント"),
    "11월23일~11월30일 시간대 할인요금": (
        "Time-based discounts, 23–30 November",
        "11月23日〜30日 時間帯割引料金",
    ),
    "11월 시간대별 할인 및 이용요금 안내(11월9일~11월30일 까지)": (
        "November time-based discounts and fees (9–30 November)",
        "11月 時間帯別割引・利用料金（11月9日〜30日）",
    ),
    "11월1일~8일 이용요금 안내": ("Fees for 1–8 November", "11月1日〜8日 利用料金のご案内"),
    "전기차 충전시설 설치 완료 및 이용안내": (
        "EV charging stations now installed",
        "電気自動車充電設備の設置完了と利用案内",
    ),
    "【축하】홀인원 이벤트 두번째 주인공 탄생을 축하드려요.": (
        "[Congratulations] Our second hole-in-one winner",
        "【おめでとう】ホールインワンイベント第2弾の当選者誕生",
    ),
    "【축하】홀인원 이벤트 첫번째 주인공 탄생을 축하드려요.": (
        "[Congratulations] Our first hole-in-one winner",
        "【おめでとう】ホールインワンイベント第1弾の当選者誕生",
    ),
    "10월1일~31일 이용요금 안내": ("Fees for 1–31 October", "10月1日〜31日 利用料金のご案内"),
    "2026년 추석 명절 운영 안내": ("Chuseok 2026 holiday operation", "2026年 秋夕（チュソク）営業のご案内"),
    "동시티업 안내": ("Simultaneous tee times", "同時ティーアップのご案内"),
    "12월 이용요금표": ("December fee schedule", "12月利用料金表"),
    "25일 명절 당일 특별 이벤트": ("Holiday special event on the 25th", "25日 祝日当日の特別イベント"),
    "9월 우먼데이 특별 이벤트": ("September Women's Day special event", "9月ウィメンズデー特別イベント"),
    "홀인원 이벤트 안내": ("Hole-in-one event", "ホールインワンイベントのご案内"),
    "카트비 인상 안내": ("Cart fee increase", "カート料金改定のお知らせ"),
    "11월 이용요금표": ("November fee schedule", "11月利用料金表"),
    "웅포컨트리클럽 2027년 연단체 모집": ("Ungpo CC 2027 annual group bookings", "熊浦CC 2027年 年間団体募集"),
    "고객님의 홀인원을 기원해요!": ("Wishing you a hole-in-one!", "お客様のホールインワンを願っています！"),
    "7~8월 1박 2일 패키지": ("July–August two-day package", "7〜8月 1泊2日パッケージ"),
    "생일자 내장 시 본인 그린피 50% 할인": (
        "50% off the green fee for a player celebrating a birthday",
        "誕生日の本人グリーンフィー50%割引",
    ),
    "27홀 라운드 9홀 무료": ("27-hole round with 9 holes free", "27ホールラウンドで9ホール無料"),
    "우리끼리 여유롭게 2인 플레이": ("Relaxed two-player play", "気軽に2人プレー"),
    "26-27 장수스테이 객실 이용권 판매": (
        "Jangsu Stay room vouchers for 2026–27",
        "26-27 長水ステイ客室利用券の販売",
    ),
    "12/01~12/13 2인라운드 이벤트": ("Two-player round event, 1–13 December", "12/01〜12/13 2人ラウンドイベント"),
    "11월 마지막 3일 단풍이벤트": (
        "Autumn foliage event, last three days of November",
        "11月最後の3日間 紅葉イベント",
    ),
    "2026년 12월 그린피 안내": ("December 2026 green fee notice", "2026年12月グリーンフィーのご案内"),
    "월드컵골프장 그린 백핀 깃발 색상 변경 안내": (
        "World Cup GC: green back-pin flag colour change",
        "ワールドカップGC グリーン奥ピンフラッグの色変更",
    ),
    "2027년 패키지 연단체 회원 모집": (
        "2027 package annual group members",
        "2027年 パッケージ年間団体会員募集",
    ),
    "2027년 일반 연단체 회원 모집": ("2027 general annual group members", "2027年 一般年間団体会員募集"),
    "12월 요금 안내": ("December fee notice", "12月料金のご案内"),
    "11월 요금 안내": ("November fee notice", "11月料金のご案内"),
    "12월 이벤트 요금 안내": ("December event rates", "12月イベント料金のご案内"),
    "2027년 연단체 모집안내": ("2027 annual group bookings", "2027年 年間団体募集のご案内"),
    "11월 이벤트 요금 안내": ("November event rates", "11月イベント料金のご案内"),
    "셀프카트비 인상": ("Self-drive cart fee increase", "セルフカート料金改定"),
    "써미트CC 골프시즌권 판매": ("Summit CC golf season passes", "サミットCC ゴルフシーズン券販売"),
    "2026년 연단체 모집 안내": ("2026 annual group bookings", "2026年 年間団体募集のご案内"),
    "12월 이용요금 공지(2026.11.02) — 기준요금 주중 199,000·주말 259,000": (
        "December fee notice (2026.11.02): standard rate KRW 199,000 on weekdays and KRW 259,000 at weekends",
        "12月利用料金のお知らせ（2026.11.02）基準料金は平日199,000・週末259,000ウォン",
    ),
    "18홀 코스 공사 완료, 클럽하우스 사용승인 후 체육시설업 조건부 등록 신청 예정(2026-08 보도)": (
        "18-hole course completed; conditional fitness-facility registration to follow clubhouse approval (report, 2026.08)",
        "18ホールコース工事完了、クラブハウス使用承認後に体育施設業の条件付き登録を申請予定（2026.08報道）",
    ),
    "12월 1박2일 송년 객실 무료 이벤트": (
        "December two-day year-end free room event",
        "12月 1泊2日 年末客室無料イベント",
    ),
    "엠버서더 프로 모집": ("Ambassador pro recruitment", "アンバサダープロ募集"),
    "2027년 연 단체 모집 안내": ("2027 annual group bookings", "2027年 年間団体募集のご案内"),
    "26∼27년 혹한기 체력단련장 운영 안내": (
        "2026–27 cold-weather season operation of the training facility",
        "26〜27年 厳寒期 体力鍛錬場の営業案内",
    ),
    "동여주체력단련장 분실물 안내": (
        "Dongyeoju training centre lost and found",
        "東驪州体力鍛錬場 落とし物のお知らせ",
    ),
    "동여주체력단련장 냉탕 미운영 안내": (
        "Dongyeoju training centre: cold bath out of service",
        "東驪州体力鍛錬場 冷水風呂休止のお知らせ",
    ),
    "2027년 체력단련장 예비역 단체팀 신청 세부안내": (
        "2027 reservist group team applications: details",
        "2027年 体力鍛錬場 予備役団体チーム申請の詳細",
    ),
    "체력단련장 동절기 공휴일 예비역 배정 제한 안내": (
        "Training facility: limits on reservist allocations over the winter holidays",
        "体力鍛錬場 冬季祝日の予備役割当制限のお知らせ",
    ),
    "2027년도 체력단련장 예비역 단체팀 모집 안내": (
        "2027 reservist group team recruitment for the training facility",
        "2027年 体力鍛錬場 予備役団体チーム募集のご案内",
    ),
    "27홀 개발행위허가 변경접수완료": (
        "27-hole development permit amendment filed",
        "27ホール開発行為許可の変更届出完了",
    ),
}

filled = 0
missing_titles = set()
for c in data["courses"]:
    b = c.get("briefing") or {}
    items = (b.get("notices") or {}).get("items") or []
    if not items:
        continue
    for lang, pos in (("en", 0), ("jp", 1)):
        cur = ((((c.get("i18n") or {}).get(lang) or {}).get("briefing") or {}).get("notices") or {}).get("items") or []
        if len(cur) == len(items):
            continue
        out = []
        ok = True
        for it in items:
            tr = T.get(it.get("title") or "")
            if not tr:
                missing_titles.add(it.get("title"))
                ok = False
                break
            entry = {"title": tr[pos]}
            if it.get("date"):
                entry["date"] = it["date"]
            out.append(entry)
        if not ok:
            continue
        buf = c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("briefing", {})
        buf.setdefault("notices", {})["items"] = out
        filled += 1

# --------------------------- 7) 일본어 'グリーンフィ/キャディフィ' 끝 장음 누락 정리
JP_FIX = [
    (re.compile(r"グリーンフィ(?!ー)"), "グリーンフィー"),
    (re.compile(r"キャディフィ(?!ー)"), "キャディフィー"),
]


def fix_jp(obj):
    if isinstance(obj, dict):
        return {k: fix_jp(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fix_jp(v) for v in obj]
    if isinstance(obj, str):
        out = obj
        for pat, rep in JP_FIX:
            out = pat.sub(rep, out)
        return out
    return obj


def jp_count(obj):
    if isinstance(obj, dict):
        return sum(jp_count(v) for v in obj.values())
    if isinstance(obj, list):
        return sum(jp_count(v) for v in obj)
    if isinstance(obj, str):
        return sum(len(pat.findall(obj)) for pat, _ in JP_FIX)
    return 0


jp_fixed = 0
for c in data["courses"]:
    jpb = (c.get("i18n") or {}).get("jp")
    if not jpb:
        continue
    jp_fixed += jp_count(jpb)
    c["i18n"]["jp"] = fix_jp(jpb)

# --------------------------- 8) 알림 카드·공지 목록과 겹치는 공지 요약 문구 정리
cid = "kr-golf-0165"
brief(cid)["recent_notice_text"] = (
    "1월 비회원 그린피와 경기 시간 안내를 올렸어요\n"
    "• 1월에는 전 시간 주중 10만 원, 주말·공휴일 16만 원을 적용해요(정상가 21만·26만 원)\n"
    "• 1월 경기 시간은 9:40~12:00이에요"
)
i18n(cid, "en").setdefault("briefing", {})["recent_notice_text"] = (
    "January visitor green fees and play times are posted\n"
    "• In January the applied rate is 100,000 won on weekdays and 160,000 won on weekends and holidays at all tee times (list price 210,000 and 260,000 won)\n"
    "• January tee times run 09:40–12:00"
)
i18n(cid, "jp").setdefault("briefing", {})["recent_notice_text"] = (
    "1月のビジターグリーンフィーと競技時間の案内を掲載しました\n"
    "• 1月は全時間帯で平日10万ウォン、週末・祝日16万ウォンを適用します（正規料金21万・26万ウォン）\n"
    "• 1月の競技時間は9:40〜12:00です"
)

cid = "kr-golf-0438"
brief(cid)["recent_notice_text"] = (
    "12월 그린피와 2027년 연단체 추가모집 공지가 올라와 있어요\n"
    "• 3인 내장 추가요금은 3~11월 인당 2만 원, 12~2월 인당 1만 원이에요"
)
i18n(cid, "en").setdefault("briefing", {})["recent_notice_text"] = (
    "December green fees and the 2027 annual group booking notice are posted\n"
    "• The extra charge for three players is 20,000 won per person from March to November and 10,000 won from December to February"
)
i18n(cid, "jp").setdefault("briefing", {})["recent_notice_text"] = (
    "12月のグリーンフィーと2027年 年間団体 追加募集のお知らせを掲載しました\n"
    "• 3人での入場は1人あたり3〜11月2万ウォン、12〜2月1万ウォンの追加料金がかかります"
)

SRC.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"일본어 장음 표기 정리: {jp_fixed}곳")
print(f"저장: {SRC}")
print(f"공지 번역 채움: {filled}개 언어 블록")
if missing_titles:
    print("번역 누락 제목:", sorted(missing_titles))
