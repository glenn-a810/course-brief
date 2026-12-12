#!/usr/bin/env python3
"""2026-12-13 일일 패치 후처리 — 공식 1차 출처 대조와 후속 검수 3건 판정 결과.

1) 유니밸리(0316) — 12월 스페셜 그린피 공지(2026.11.16, 12.01~12.31) 본문을 직접 확인해
   9홀 35,000/55,000·18홀 30,000~50,000/50,000~70,000·카트 90,000·캐디 140,000을 확인했다.
   다만 공지 요약의 적용 기간이 '12/1~12/20'으로 남아 있어 공지와 맞춘다(12/1~12/31).
2) 센테리움(0262) — 동계휴장 미확인 알림 상세에 붙은 수집일 문구
   ("2026년 12월 13일 공지 목록을 다시 확인했지만")를 빼고 사실만 남긴다(KO/EN/JP).
3) 세현(0175) — 1월 예약창은 12월 13일부터 열렸다. 어제 넣은 '13일부터'를 살려
   "13일부터 열려 1월 1~31일 모두 예약할 수 있고"로 정밀화한다(KO/EN/JP).
4) 지산퍼블릭(0182) — 관측 최저가 URL이 inwon `k78`(블루원용인CC)이었다. 인원에
   '지산퍼블릭' 골프장 자체가 없어(검색 결과 0), 값 110,000/160,000은 블루원용인의
   시세였다. 값과 URL을 비우고 사유를 적는다. 12월 7일부터 동계휴장 중이다.
5) 서원밸리(0203) — 관측 최저가 URL이 inwon `k30`(서원힐스CC)이었다. 서원밸리 자체
   페이지는 `k33`이며 "온라인 예약 서비스에 빈자리를 올리지 않는 골프장"으로 안내한다.
   값 110,000/115,000은 서원힐스 시세이므로 비우고 사유를 적는다.
6) 상떼힐(0496) — 익산CC(0498)와 같은 주소·홈페이지지만 중복이 아니다. 공식 홈페이지
   기준 익산CC는 18홀, 상떼힐은 6홀 퍼블릭(063-838-0630)으로 따로 운영한다. 다만
   관측 최저가가 18홀 페이지 `k331` 값(80,000/100,000)이라 6홀 코스에 붙일 수 없고,
   6홀 요금은 로그인·전화 예약만 있어 공개 시세가 없다. 값을 비우고 9홀 표기도 고친다.
7) 한라산CC(0415) — 티픽 페이지가 오늘 '평일 12만·주말 15만'(실거래 13.5만, 관측 867건)을
   그대로 보여줘 값이 유효함을 확인했다. 확인일만 2026-12-13으로 올린다.
8) 일레븐CC(0266)·한원CC(0186) — 공지 본문에 있는 조건 두 가지(홀별 정산에도 면제,
   조식 2인 3만 원)를 요금 메모에 보탠다(KO/EN/JP).
9) 시설·운영 메모에 남은 11-27 수집 문구 — 25곳 123필드가
   "1박2일골프 시설·기타 요약(2차 공개자료, 2026-11-27 조회)"로 시작해 상세 화면
   부대시설 카드에 출처·조회일이 그대로 보였다. 사용자에게 필요한 안내 문장으로 바꾼다.

    python3 scripts/polish_daily_patch_2026_12_13.py [--apply]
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


# 1) 유니밸리 — 공지 적용기간 정정
UNIVALLEY_RECENT = {
    "ko": "12월 스페셜 그린피 적용(12/1~12/31)",
    "en": "December special green fees apply (12/1–12/31)",
    "jp": "12月スペシャルグリーンフィー適用（12/1〜12/31）",
}

# 2) 센테리움 — 수집일 문구 제거
CENTUM_DETAIL = {
    "ko": "지난 시즌에는 2025년 12월 17일 동계휴장 안내가 있었어요. 이번 시즌 휴장 공지는 아직 없고, 가장 최근 공지는 10월 23일 성금 기탁 소식이에요.",
    "en": "Last season a winter closure notice was posted on 17 December 2025. This season's closure notice is still not posted; the latest notice is a donation news item from 23 October.",
    "jp": "前シーズンは2025年12月17日に冬季休場の案内がありました。今シーズンの休場案内はまだなく、最新の案内は10月23日の寄付のお知らせです。",
}

# 3) 세현 — 1월 예약창 오픈일
SEHYEON_OLD = {
    "ko": "2027년 1월 예약창이 열려 1월 1~31일 모두 예약할 수 있고",
    "en": "The January 2027 window is open for every day from 1 to 31 January",
    "jp": "2027年1月の予約画面が開いており、1月1〜31日すべて予約できます",
}
SEHYEON_NEW = {
    "ko": "2027년 1월 예약창이 13일부터 열려 1월 1~31일 모두 예약할 수 있고",
    "en": "The January 2027 window opened on 13 December, so every day from 1 to 31 January can be booked",
    "jp": "2027年1月の予約画面は13日から開いており、1月1〜31日すべて予約できます",
}

# 4) 지산퍼블릭 — 블루원용인CC(k78) 오귀속 비우기
JISAN_MARKET = {
    "ko": {
        "source": "공개 예약 시세 없음(동계 휴장)",
        "note": "지산퍼블릭은 공개 예약처에 티타임을 올리지 않아 시세가 없어요. 12월 7일부터 동계 휴장 중이라 재개장한 뒤에 확인할 수 있어요.",
    },
    "en": {
        "source": "No public market price (winter closure)",
        "note": "Jisan Public does not list tee times on public booking channels, so there is no market price. It has been closed for winter since 7 December, so the price can be checked after it reopens.",
    },
    "jp": {
        "source": "公開予約の相場なし（冬季休場）",
        "note": "智山パブリックは公開予約サイトにティータイムを掲載していないため、相場がありません。12月7日から冬季休場中のため、再開後に確認できます。",
    },
}

# 5) 서원밸리 — 서원힐스CC(k30) 오귀속 비우기
SEOWON_MARKET = {
    "ko": {
        "source": "공개 예약 시세 없음(회원제)",
        "note": "온라인 예약처에 빈자리를 올리지 않는 골프장이라 시세가 없어요. 공식 요금표로 안내해 드려요.",
    },
    "en": {
        "source": "No public market price (members-only)",
        "note": "This members-only course does not list open tee times online, so there is no market price. The official rate table is shown instead.",
    },
    "jp": {
        "source": "公開予約の相場なし（会員制）",
        "note": "オンライン予約サイトに空きを掲載していないゴルフ場のため、相場がありません。公式の料金表をご案内します。",
    },
}

# 6) 상떼힐 — 6홀 퍼블릭, 18홀 페이지(k331) 값 비우기
SANTEHILL_MARKET = {
    "ko": {
        "source": "공개 예약 시세 없음(6홀 퍼블릭)",
        "note": "6홀 퍼블릭 코스라 공개 예약처에 시세를 올리지 않아요. 예약과 요금은 공식 홈페이지나 전화로 확인해 주세요.",
    },
    "en": {
        "source": "No public market price (6-hole public course)",
        "note": "This six-hole public course does not list tee times on public booking channels, so there is no market price. Check booking and rates on the official website or by phone.",
    },
    "jp": {
        "source": "公開予約の相場なし（6ホール・パブリック）",
        "note": "6ホールのパブリックコースのため、公開予約サイトに相場を掲載していません。予約と料金は公式サイトか電話でご確認ください。",
    },
}

# 8) 일레븐CC — 홀별 정산에도 면제
ELEVEN_EXTRA = {
    "ko": "\n• 홀별로 정산해도 그린피 면제가 그대로 적용돼요",
    "en": "\n• The green-fee waiver still applies when a round is settled hole by hole",
    "jp": "\n• ホール単位で精算してもグリーンフィー免除は適用されます",
}

# 9) 시설·운영 메모의 11-27 수집 문구
LEGACY_NOTE_PREFIX = {
    "ko": "1박2일골프 시설·기타 요약(2차 공개자료,",
    "en": "One Night Two Days Golf facility summary (2nd public data,",
    "jp": "1泊2日ゴルフ施設・その他まとめ（2次公開資料、",
}
LEGACY_NOTE_NEW = {
    "ko": "부대시설과 운영 정보는 바뀔 수 있어요. 예약 전에 공식 채널에서 한 번 더 확인해 주세요.",
    "en": "Facility and operating details can change. Please check the official channel once more before booking.",
    "jp": "施設・運営情報は変わることがあります。予約前に公式チャネルで今一度ご確認ください。",
}


# 8) 한원CC — 조식 2인 3만 원
HANWON_EXTRA = {
    "ko": "\n• 조식을 이용하면 2인 3만 원이에요",
    "en": "\n• Breakfast is KRW 30,000 for two",
    "jp": "\n• 朝食を利用する場合は2名で3万ウォンです",
}


def patch_course(c, cid: str, changes: list[str]) -> None:
    name = c.get("meta", {}).get("name") or cid

    if cid == "kr-golf-0316":
        c["briefing"]["recent_notice_text"] = UNIVALLEY_RECENT["ko"]
        for lang in ("en", "jp"):
            node = get_path(c, f"i18n.{lang}.briefing")
            if isinstance(node, dict):
                node["recent_notice_text"] = UNIVALLEY_RECENT[lang]
        changes.append(f"{cid}({name}) 공지 요약 적용기간 12/1~12/31")

    elif cid == "kr-golf-0262":
        c["briefing"]["alert"]["detail"] = CENTUM_DETAIL["ko"]
        for lang in ("en", "jp"):
            node = get_path(c, f"i18n.{lang}.briefing.alert")
            if isinstance(node, dict):
                node["detail"] = CENTUM_DETAIL[lang]
        changes.append(f"{cid}({name}) 알림 상세에서 수집일 문구 제거")

    elif cid == "kr-golf-0175":
        for lang in ("ko", "en", "jp"):
            base = "" if lang == "ko" else f"i18n.{lang}."
            path = f"{base}fee.note"
            old = get_path(c, path)
            if isinstance(old, str) and SEHYEON_OLD[lang] in old:
                set_path(c, path, old.replace(SEHYEON_OLD[lang], SEHYEON_NEW[lang]))
                changes.append(f"{cid}({name}) fee.note 1월 예약창 13일 오픈({lang})")

    elif cid == "kr-golf-0182":
        m = c["fee"]["market"]
        m["weekday_min"] = None
        m["weekend_min"] = None
        m["url"] = None
        m["checked_at"] = "2026-12-13"
        m["source"] = JISAN_MARKET["ko"]["source"]
        m["note"] = JISAN_MARKET["ko"]["note"]
        for lang in ("en", "jp"):
            node = get_path(c, f"i18n.{lang}.fee.market")
            if isinstance(node, dict):
                node["source"] = JISAN_MARKET[lang]["source"]
                node["note"] = JISAN_MARKET[lang]["note"]
        changes.append(f"{cid}({name}) 블루원용인 URL·시세 비움(동계 휴장)")

    elif cid == "kr-golf-0203":
        m = c["fee"]["market"]
        m["weekday_min"] = None
        m["weekend_min"] = None
        m["url"] = "https://inwon.kr/c/k33"
        m["checked_at"] = "2026-12-13"
        m["source"] = SEOWON_MARKET["ko"]["source"]
        m["note"] = SEOWON_MARKET["ko"]["note"]
        for lang in ("en", "jp"):
            node = get_path(c, f"i18n.{lang}.fee.market")
            if isinstance(node, dict):
                node["source"] = SEOWON_MARKET[lang]["source"]
                node["note"] = SEOWON_MARKET[lang]["note"]
        changes.append(f"{cid}({name}) 서원힐스 URL·시세 비움(회원제)")

    elif cid == "kr-golf-0496":
        m = c["fee"]["market"]
        m["weekday_min"] = None
        m["weekend_min"] = None
        m["url"] = None
        m["checked_at"] = "2026-12-13"
        m["source"] = SANTEHILL_MARKET["ko"]["source"]
        m["note"] = SANTEHILL_MARKET["ko"]["note"]
        for lang in ("en", "jp"):
            node = get_path(c, f"i18n.{lang}.fee.market")
            if isinstance(node, dict):
                node["source"] = SANTEHILL_MARKET[lang]["source"]
                node["note"] = SANTEHILL_MARKET[lang]["note"]
        c["fee"]["holes"] = 6
        changes.append(f"{cid}({name}) 18홀 페이지 공유 시세 비움·fee.holes 6홀 표기")

    elif cid == "kr-golf-0415":
        c["fee"]["market"]["checked_at"] = "2026-12-13"
        changes.append(f"{cid}({name}) 관측 확인일 2026-12-13(값 동일 확인)")

    elif cid == "kr-golf-0266":
        for lang in ("ko", "en", "jp"):
            base = "" if lang == "ko" else f"i18n.{lang}."
            path = f"{base}fee.note"
            old = get_path(c, path)
            if isinstance(old, str) and "홀별" not in old and "hole by hole" not in old and "ホール" not in old:
                set_path(c, path, old + ELEVEN_EXTRA[lang])
                changes.append(f"{cid}({name}) fee.note 홀별 정산 조건({lang})")

    elif cid == "kr-golf-0186":
        for lang in ("ko", "en", "jp"):
            base = "" if lang == "ko" else f"i18n.{lang}."
            path = f"{base}fee.note"
            old = get_path(c, path)
            if isinstance(old, str) and "조식" not in old and "Breakfast" not in old and "朝食" not in old:
                set_path(c, path, old + HANWON_EXTRA[lang])
                changes.append(f"{cid}({name}) fee.note 조식 조건({lang})")


def scrub_legacy_facility_notes(c: dict) -> int:
    """facilities/ops 의 .note 에 남은 11-27 수집 문구를 사용자 안내로 바꾼다."""
    n = 0

    def walk(node, lang: str) -> None:
        nonlocal n
        if isinstance(node, dict):
            for k, v in node.items():
                if isinstance(v, str) and k == "note" and v.startswith(LEGACY_NOTE_PREFIX[lang]):
                    node[k] = LEGACY_NOTE_NEW[lang]
                    n += 1
                elif isinstance(v, (dict, list)):
                    walk(v, lang)
        elif isinstance(node, list):
            for v in node:
                if isinstance(v, (dict, list)):
                    walk(v, lang)

    for block in ("facilities", "ops"):
        if isinstance(c.get(block), dict):
            walk(c[block], "ko")
    for lang in ("en", "jp"):
        node = get_path(c, f"i18n.{lang}")
        if isinstance(node, dict):
            for block in ("facilities", "ops"):
                if isinstance(node.get(block), dict):
                    walk(node[block], lang)
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    data = json.load(open(SOURCE, encoding="utf-8"))
    index = {c["course_id"]: c for c in data["courses"]}
    changes: list[str] = []
    for cid in ("kr-golf-0316", "kr-golf-0262", "kr-golf-0175", "kr-golf-0182",
                "kr-golf-0203", "kr-golf-0496", "kr-golf-0415", "kr-golf-0266", "kr-golf-0186"):
        c = index.get(cid)
        if c is None:
            print("없는 구장:", cid)
            continue
        patch_course(c, cid, changes)

    legacy = 0
    for c in data["courses"]:
        legacy += scrub_legacy_facility_notes(c)
    if legacy:
        changes.append(f"시설·운영 메모의 11-27 수집 문구 {legacy}필드 정리")

    for line in changes:
        print(" -", line)
    print("변경", len(changes), "건", "· apply" if args.apply else "· preview")
    if args.apply:
        json.dump(data, open(SOURCE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("저장:", SOURCE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
