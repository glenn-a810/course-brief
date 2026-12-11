#!/usr/bin/env python3
"""2026-12-12 일일 패치 후처리 — 공식 1차 출처 대조와 소스 페이지 재확인에서 나온 정정.

1) 세현(0175) — 공개 예약처 값이 동계 패키지 상품이라 어제 붙였던 안내 문구가
   오늘 패치에서 일반 문구로 되돌아갔다. 패키지 혼재 안내를 복구하고, 1월 예약창은
   13일부터 열린다는 사실(공식 실시간 예약창)을 반영한다.
2) 레이크우드(0138) — 공식 공지는 "폭설 등 기상상황에 따라 당겨질 수 있음"인데
   알림 상세가 "길어질 수"로 반대 의미였다(EN/JP 포함).
3) 진양밸리(0241) — 공식 공지에 없는 "재개장일은 따로 공지할 예정"을 사실대로 고친다.
4) 카스카디아(0469) — 동계휴장 공지가 공지 목록에만 있어 `#/alerts` 에 기간 없이
   떠 있었다. 공식 공지(2026.12.14~별도 공지시까지)로 확정 알림을 만든다.
5) 골프존카운티 진천(0246) — 대표 그린피가 181,000/231,000원(어느 달과도 맞지 않는 값)이었다.
   공식 12월 그린피(12/14~31 단부제 주중 110,000원·일요일 150,000원)로 교체한다.
6) 아난티 중앙(0248) — 공식 12월 이용요금표의 비회원 12/14~31 값은 90,000/110,000원인데
   대표 그린피·안내 문구가 100,000/130,000원으로 어긋나 있었다.
7) 곤지암(0103) — 티픽 실거래가 평일 15만·주말 20만인데 우리 데이터 주중 값만 200,000원으로
   남아 있었다. 클럽72 하늘(0074)·뉴서울(0106)도 소스 페이지 값과 5,000~10,000원 달랐다.
8) 화성골프클럽(0230) — 9홀 구장인데 18홀 기준처럼 읽히는 시세 안내였다.
9) 중문GC(0396)·구미(0319) — 티픽 실거래의 성격(양도·할인·조인 매물)을 안내에 밝힌다.

    python3 scripts/polish_daily_patch_2026_12_12.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")


def set_path(obj: dict, path: str, value) -> None:
    keys = path.split(".")
    cur = obj
    for k in keys[:-1]:
        nxt = cur.get(k)
        if not isinstance(nxt, dict):
            nxt = {}
            cur[k] = nxt
        cur = nxt
    cur[keys[-1]] = value


def get_path(obj, path: str):
    cur = obj
    for k in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


# 1) 세현 — 패키지 혼재 안내 복구 + 1월 예약창 13일 오픈
SEHYEON_MARKET_NOTE = {
    "ko": "공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 요금이에요. 동계 패키지 상품이 섞여 있어 공식 일반예약가와 다를 수 있어요.",
    "en": "The lowest per-person rate among 4-player, 18-hole tee times on public booking channels. Winter package products are mixed in, so it can differ from the official regular price.",
    "jp": "公開予約サイトに掲載された4人・18ホールのティータイムのうち、最も安い1人料金です。冬季パッケージ商品が含まれるため、公式の一般予約価格と異なる場合があります。",
}
SEHYEON_JAN_KO = ("2027년 1월은 단부제로 월~목 110,000원, 금요일 120,000원, 토·공휴일·일요일 150,000원이고 "
                  "2027년 1월 예약창은 13일부터 열려 있어요")
SEHYEON_JAN_OLD_KO = ("2027년 1월은 단부제로 월~목 110,000원, 금요일 120,000원, 토·공휴일·일요일 150,000원이고 "
                      "1월 예약창도 열려 있어요")
SEHYEON_JAN_EN_OLD = ("January 2027 uses single-flight pricing: 110,000 won Monday to Thursday, 120,000 won on Friday and "
                      "150,000 won on Saturdays, holidays and Sundays; the January booking window is also open")
SEHYEON_JAN_EN_NEW = ("January 2027 uses single-flight pricing: 110,000 won Monday to Thursday, 120,000 won on Friday and "
                      "150,000 won on Saturdays, holidays and Sundays, and the January booking window opens from 13 January")
SEHYEON_JAN_JP_OLD = ("2027年1月は単部制で月〜木110,000ウォン、金曜120,000ウォン、土曜・祝日・日曜150,000ウォンで、"
                      "1月の予約画面も開いています")
SEHYEON_JAN_JP_NEW = ("2027年1月は単部制で月〜木110,000ウォン、金曜120,000ウォン、土曜・祝日・日曜150,000ウォンで、"
                      "1月の予約画面は13日から開いています")

# 5) 진천 — 공식 12월 그린피
JINCHEON_TEXT = {
    "weekday_text": "130,000~145,000원 (12월 1~13일) / 110,000원 (12월 14~31일 단부제)",
    "weekend_text": "170,000~190,000원 (12월 1~13일) / 150,000원 (12월 14~31일 단부제)",
    "basis": "1인·18홀 기준(2026년 12월·2027년 1월 그린피 공지). 카트비 100,000원·캐디피 150,000원은 따로예요.",
}
JINCHEON_I18N = {
    "en": {
        "weekday_text": "KRW 130,000–145,000 (1–13 Dec) / KRW 110,000 (14–31 Dec, single flight)",
        "weekend_text": "KRW 170,000–190,000 (1–13 Dec) / KRW 150,000 (14–31 Dec, single flight)",
        "basis": "Per person, 18 holes, based on the official December 2026 and January 2027 green fee notices. Cart fee of KRW 100,000 and caddie fee of KRW 150,000 are separate.",
    },
    "jp": {
        "weekday_text": "130,000〜145,000ウォン（12月1〜13日）／110,000ウォン（12月14〜31日 単部制）",
        "weekend_text": "170,000〜190,000ウォン（12月1〜13日）／150,000ウォン（12月14〜31日 単部制）",
        "basis": "1人・18ホール基準（2026年12月・2027年1月の公式グリーンフィー案内）。カート代100,000ウォン・キャディフィー150,000ウォンは別途です。",
    },
}

# 6) 아난티 중앙 — 공식 12월 이용요금(비회원)
ANANTI = {
    "weekday": 90000,
    "weekend": 110000,
    "weekday_text": "90,000원 (12월 14~31일 비회원 단부제)",
    "weekend_text": "110,000원 (12월 14~31일 비회원) / 12월 7~13일 160,000원",
    "basis": "1인·18홀 비회원 기준(2026년 12월 이용요금 안내). 12월 5~6일 주말 160,000~180,000원, 12월 7~13일 주중 120,000원·주말 160,000원이었어요.",
    "note": "\n".join([
        "• 12월 14~31일은 단부제로 비회원 주중 90,000원, 주말 110,000원이에요",
        "• 12월 1~4일은 2부제로 주중 130,000~150,000원, 12월 5~6일 주말은 160,000~180,000원이었어요",
        "• 12월 7~13일은 단부제로 주중 120,000원, 주말 160,000원이었어요",
        "• 12월 25일은 주말 요금을 받고, 카트비는 1대 100,000원이에요",
        "• 2027년 1월 1~28일은 동계휴장이에요",
    ]),
}
ANANTI_I18N = {
    "en": {
        "weekday_text": "KRW 90,000 (14–31 Dec, non-member single flight)",
        "weekend_text": "KRW 110,000 (14–31 Dec, non-member) / KRW 160,000 (7–13 Dec)",
        "basis": "Per person, 18 holes, non-member, from the official December 2026 rate notice. Weekend 5–6 December was KRW 160,000–180,000 and 7–13 December was KRW 120,000 on weekdays and KRW 160,000 at weekends.",
        "note": "\n".join([
            "• From 14 to 31 December single-flight rates are KRW 90,000 on weekdays and KRW 110,000 at weekends for non-members",
            "• 1–4 December ran two flights at KRW 130,000–150,000 on weekdays, and the 5–6 December weekend was KRW 160,000–180,000",
            "• 7–13 December ran a single flight at KRW 120,000 on weekdays and KRW 160,000 at weekends",
            "• 25 December is charged at the weekend rate and the cart fee is KRW 100,000 per cart",
            "• The course closes for winter from 1 to 28 January 2027",
        ]),
    },
    "jp": {
        "weekday_text": "90,000ウォン（12月14〜31日 ビジター単部制）",
        "weekend_text": "110,000ウォン（12月14〜31日 ビジター）／12月7〜13日 160,000ウォン",
        "basis": "1人・18ホールのビジター基準（2026年12月利用料金案内）。12月5〜6日の週末は160,000〜180,000ウォン、12月7〜13日は平日120,000ウォン・週末160,000ウォンでした。",
        "note": "\n".join([
            "• 12月14〜31日は単部制でビジター平日90,000ウォン、週末110,000ウォンです",
            "• 12月1〜4日は2部制で平日130,000〜150,000ウォン、12月5〜6日の週末は160,000〜180,000ウォンでした",
            "• 12月7〜13日は単部制で平日120,000ウォン、週末160,000ウォンでした",
            "• 12月25日は週末料金が適用され、カート代は1台100,000ウォンです",
            "• 2027年1月1〜28日は冬季休場です",
        ]),
    },
}

# 9) 중문GC·구미 — 티픽 실거래 성격 안내
JUNGMUN_NOTE = {
    "ko": "공식 예약창은 12월 13~19일 다시 열렸지만 가격은 공개하지 않아요. 여기 값은 공개 예약처·양도 채널에 올라온 최근 실거래 가운데 가장 낮은 금액이라 정상 예약가와 다를 수 있어요.",
    "en": "The official booking window reopened for 13–19 December but does not publish prices. The figure here is the lowest of recent deals on public booking and resale channels, so it can differ from a regular booking price.",
    "jp": "公式予約画面は12月13〜19日に再開しましたが、価格は公開していません。ここでの金額は公開予約サイト・譲渡チャネルに出た最近の実取引のうち最も低い金額のため、通常の予約価格と異なる場合があります。",
}
GUMI_NOTE = {
    "ko": "공개 예약처에 정상 예약 매물이 거의 없고, 다른 팀에 합류하는 조인·양도 매물이 섞여 있어요. 4인 팀으로 예약할 때와 다를 수 있어요.",
    "en": "Public booking channels carry few regular tee times for this course; most listings are join-a-team or resale offers, so the price can differ from a four-player team booking.",
    "jp": "公開予約サイトには通常予約の枠がほとんどなく、他の組に合流するジョインや譲渡の枠が混ざっています。4人1組で予約する場合とは異なることがあります。",
}

HWASEONG_NOTE = {
    "ko": "공시된 요금이 아니라 최근 실제 예약된 값 가운데 가장 낮은 금액이에요. 9홀 규모라 18홀 기준과 달라요.",
    "en": "This is not a published rate but the lowest of recent actual bookings. This is a 9-hole course, so it is not comparable with 18-hole rates.",
    "jp": "公表料金ではなく、最近の実際の予約のうち最も低い金額です。9ホール規模のため18ホール基準とは異なります。",
}

GONJIAM_NOTE = {
    "ko": "공개 채널에 올라온 최근 실거래 가운데 가장 싼 1인 그린피예요. 2026.12.14부터 동계휴장이라 그 전에 잡힌 값이에요.",
    "en": "The lowest per-person green fee among recent deals on public channels. The course closes for winter from 2026.12.14, so the figure is from before the closure.",
    "jp": "公開チャネルに出た最近の実取引のうち最も安い1人グリーンフィーです。2026.12.14から冬季休場のため、それ以前の取引の値です。",
}

CASCADIA_ALERT = {
    "type": "winter_closure",
    "level": "closure",
    "confirmed": True,
    "summary": "시설 보수·리뉴얼로 2026년 12월 14일부터 동계휴장이에요",
    "detail": "시설 보수와 리뉴얼 작업 때문에 예정보다 일찍 동계휴장에 들어가요.\n• 재개장 일정은 별도 공지로 알려줄 예정이에요",
    "period": {"from": "2026-12-14", "to": None, "reopen": None},
    "checked_at": "2026-12-12",
    "source_url": "https://cascadia.kr/board/boardDetail",
}
CASCADIA_ALERT_I18N = {
    "en": {
        "summary": "Winter closure from 14 December 2026 for facility work and renewal",
        "detail": "Facility maintenance and renewal work bring the winter closure forward.\n• The reopening schedule will be announced separately",
    },
    "jp": {
        "summary": "施設補修・リニューアルのため2026年12月14日から冬季休場です",
        "detail": "施設の補修とリニューアル工事のため、予定より早く冬季休場に入ります。\n• 再開日程は別途お知らせします",
    },
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    data = json.load(open(SOURCE, encoding="utf-8"))
    rows = {c["course_id"]: c for c in data["courses"]}
    changes: list[str] = []

    # 1) 세현
    c = rows["kr-golf-0175"]
    set_path(c, "fee.market.note", SEHYEON_MARKET_NOTE["ko"])
    for lang in ("en", "jp"):
        set_path(c, f"i18n.{lang}.fee.market.note", SEHYEON_MARKET_NOTE[lang])
    note = get_path(c, "fee.note")
    if note and SEHYEON_JAN_OLD_KO in note:
        set_path(c, "fee.note", note.replace(SEHYEON_JAN_OLD_KO, SEHYEON_JAN_KO))
        changes.append("0175 fee.note 1월 예약창 13일 오픈")
    for lang, old, new in (("en", SEHYEON_JAN_EN_OLD, SEHYEON_JAN_EN_NEW), ("jp", SEHYEON_JAN_JP_OLD, SEHYEON_JAN_JP_NEW)):
        t = get_path(c, f"i18n.{lang}.fee.note")
        if t and old in t:
            set_path(c, f"i18n.{lang}.fee.note", t.replace(old, new))
    changes.append("0175 시세 안내에 동계 패키지 혼재 복구")

    # 2) 레이크우드 — 당겨질 수 있음
    c = rows["kr-golf-0138"]
    d = get_path(c, "briefing.alert.detail")
    if d and "길어질 수" in d:
        set_path(c, "briefing.alert.detail", d.replace("휴장 기간이 길어질 수 있어요", "휴장 기간이 당겨질 수 있어요"))
        changes.append("0138 알림 상세를 '당겨질 수 있음'으로")
    d = get_path(c, "i18n.en.briefing.alert.detail")
    if d and "extend the closure" in d:
        set_path(c, "i18n.en.briefing.alert.detail", d.replace("can extend the closure", "can bring the closure forward"))
    d = get_path(c, "i18n.jp.briefing.alert.detail")
    if d and "延びる" in d:
        set_path(c, "i18n.jp.briefing.alert.detail", d.replace("休場期間が延びる場合があります", "休場期間が前倒しになる場合があります"))

    # 3) 진양밸리 — 재개장 안내
    c = rows["kr-golf-0241"]
    d = get_path(c, "briefing.alert.detail")
    if d and "재개장일은 따로 공지할 예정이에요" in d:
        set_path(c, "briefing.alert.detail", d.replace("재개장일은 따로 공지할 예정이에요", "재개장 일정은 아직 안내되지 않았어요"))
        changes.append("0241 알림 상세 재개장 문구 사실대로")
    d = get_path(c, "i18n.en.briefing.alert.detail")
    if d:
        set_path(c, "i18n.en.briefing.alert.detail", d.replace("The reopening date will be announced separately",
                                                             "No reopening date has been announced yet"))
    d = get_path(c, "i18n.jp.briefing.alert.detail")
    if d:
        set_path(c, "i18n.jp.briefing.alert.detail", d.replace("再開日は別途お知らせします", "再開日はまだ案内されていません"))

    # 4) 카스카디아 — 확정 알림 추가 + basis 표기
    c = rows["kr-golf-0469"]
    set_path(c, "briefing.alert", json.loads(json.dumps(CASCADIA_ALERT)))
    for lang in ("en", "jp"):
        set_path(c, f"i18n.{lang}.briefing.alert", json.loads(json.dumps(CASCADIA_ALERT_I18N[lang])))
    basis = get_path(c, "fee.basis")
    if basis and "2026-11" in basis:
        set_path(c, "fee.basis", basis.replace("2026-11", "2026.11"))
    # 확정 알림과 같은 내용을 공지 요약이 또 말하므로 요약 문장은 비운다(알림 카드만 남긴다)
    set_path(c, "briefing.recent_notice_text", None)
    for lang in ("en", "jp"):
        brief = ((c.get("i18n") or {}).get(lang) or {}).get("briefing")
        if isinstance(brief, dict):
            brief.pop("recent_notice_text", None)
    changes.append("0469 동계휴장 확정 알림 추가(중복되는 공지 요약 문장 제거)")

    # 5) 진천 — 대표 그린피를 공식 12월 값으로
    c = rows["kr-golf-0246"]
    set_path(c, "fee.weekday", 110000)
    set_path(c, "fee.weekend", 150000)
    for k, v in JINCHEON_TEXT.items():
        set_path(c, f"fee.{k}", v)
    set_path(c, "fee.as_of", "2026-12-12")
    set_path(c, "fee.source_url", "https://www.golfzoncounty.com/golfclub/monthGreenfeeInfo?golfclubInfoTableSeq=809&golfclubSeq=4")
    for lang in ("en", "jp"):
        for k, v in JINCHEON_I18N[lang].items():
            set_path(c, f"i18n.{lang}.fee.{k}", v)
    changes.append("0246 대표 그린피 110,000/150,000원(공식 12월)로 교체")

    # 6) 아난티 중앙 — 공식 12월 이용요금
    c = rows["kr-golf-0248"]
    set_path(c, "fee.weekday", ANANTI["weekday"])
    set_path(c, "fee.weekend", ANANTI["weekend"])
    for k in ("weekday_text", "weekend_text", "basis", "note"):
        set_path(c, f"fee.{k}", ANANTI[k])
    set_path(c, "fee.as_of", "2026-12-12")
    set_path(c, "fee.source_url", "https://ananti.kr/ko/joongang/board/gcNotice/2099")
    for lang in ("en", "jp"):
        for k in ("weekday_text", "weekend_text", "basis", "note"):
            set_path(c, f"i18n.{lang}.fee.{k}", ANANTI_I18N[lang][k])
    changes.append("0248 대표 그린피 90,000/110,000원(공식 12/14~31 비회원)로 교체")

    # 7) 티픽 값 정합
    for cid, path, value in (("kr-golf-0103", "fee.market.weekday_min", 150000),
                             ("kr-golf-0074", "fee.market.weekend_min", 90000),
                             ("kr-golf-0106", "fee.market.weekday_min", 130000)):
        set_path(rows[cid], path, value)
    for lang in ("en", "jp"):
        set_path(rows["kr-golf-0103"], f"i18n.{lang}.fee.market.note", GONJIAM_NOTE[lang])
    set_path(rows["kr-golf-0103"], "fee.market.note", GONJIAM_NOTE["ko"])
    changes.append("0103 주중 150,000·0074 주말 90,000·0106 주중 130,000원(소스 페이지 값)")

    # 8) 화성 9홀 안내
    c = rows["kr-golf-0230"]
    set_path(c, "fee.market.note", HWASEONG_NOTE["ko"])
    for lang in ("en", "jp"):
        set_path(c, f"i18n.{lang}.fee.market.note", HWASEONG_NOTE[lang])
    changes.append("0230 9홀 기준 안내 추가")

    # 9) 중문GC·구미 시세 성격 안내
    for cid, note in (("kr-golf-0396", JUNGMUN_NOTE), ("kr-golf-0319", GUMI_NOTE)):
        set_path(rows[cid], "fee.market.note", note["ko"])
        for lang in ("en", "jp"):
            set_path(rows[cid], f"i18n.{lang}.fee.market.note", note[lang])
    changes.append("0396·0319 시세 성격(양도·조인) 안내")

    for ch in changes:
        print(" -", ch)
    if not args.apply:
        print("(미리보기 — 쓰려면 --apply)")
        return
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=1)
    print(f"저장: {os.path.relpath(SOURCE, ROOT)}")


if __name__ == "__main__":
    main()
