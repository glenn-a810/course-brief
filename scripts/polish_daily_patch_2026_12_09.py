#!/usr/bin/env python3
"""2026-12-09 일일 패치 검수 후처리.

병합 뒤 공식 1차 출처와 대조해 확인한 문제, 그리고 화면에 그대로 나가는 문구 문제만 고친다.
여러 번 실행해도 같은 결과가 되도록 현재 값을 확인하고 바꾼다.

1) 알림 카드와 '공지 요약'(recent_notice_text)이 같은 휴장 사실을 두 번 말하던 구장
   - 파크밸리(0438): 요약 마지막 불릿('2027년 1월 4일부터 13일까지는 휴장으로 표시') 제거(KO/EN/JP).
     예약 캘린더 확인 결과 01.04·01.07·01.13 모두 '예약 마감'으로 닫혀 있고 01.03은 '예약 없음'이었다
     → 휴장 표시가 맞다. 휴장 사실은 알림 카드가 맡는다.
   - 라비에벨(0445): 요약 첫 줄이 알림과 같은 휴장 기간을 다시 말하고 있었다
     → 남은 공지(12월 운영·2인 라운드·유선 문의 재개)만 적는다.
2) 가시 문구 ISO 날짜 → 점 표기
   - 그랜드CC(0251) fee.basis '2026-05-16 시행' → '2026.05.16 시행'
   - 0252 fee.basis '2026-11-01 공식 요금표' → '2026.11.01'
3) 공지 제목의 예약 채널 브랜드 제거(KO/EN/JP) — 0021·0032·0068·0123·0124
   '골프장 예약, 부킹 등 대 고객 서비스(직영 골프장 및 티스캐너 서비스)' → '골프장 예약·부킹 고객 서비스 안내'
4) 아덴힐(0408) 부대시설 '티업엔조이 조인방 운영해요(2024.10.21)' → '조인 라운드(개인 팀 합류)를 운영해요'
5) fee.basis 에 남은 수집 채널명 제거 — 0082·0277·0365·0371 ('원더골프가 수집한' → '공식 요금표의')
6) '#/alerts' 묵은 행의 근거 공지 정리(같은 인덱스로 KO/EN/JP 동시 제거)
   - 티클라우드(0117): '9월 휴장 안내'(2026-08-10) — 지난 시즌 공지라 날짜 없는 휴장 행을 만들었다
   - 웰리힐리퍼블릭(0479): '웰리힐리CC 동계 휴장 안내(공통 공지)' — 다른 시설(CC) 공지가 퍼블릭 게시판에
     섞여 들어와 오귀속된 행이었다
   - 웅포(0497): '그린통기작업안내' 3건(2026-05·06·09) — 지난 작업 공지

실행: python3 scripts/polish_daily_patch_2026_12_09.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

MANUAL: dict[str, dict[tuple[str, str], object]] = {
    # ── 알림 ↔ 공지 요약 중복 정리 ───────────────────────────────────────────
    "kr-golf-0438": {
        ("briefing.recent_notice_text", "ko"):
            "12월 그린피와 2027년 연단체 추가모집 공지가 올라와 있어요\n• 12월 그린피 안내\n• 2027년 연단체 추가모집 안내\n• 3인 내장 추가요금은 3~11월 인당 2만원, 12~2월 인당 1만원이에요",
        ("briefing.recent_notice_text", "en"):
            "A notice has been posted regarding the December green fee and additional recruitment of union organizations in 2027.\n• December green fee information\n• Information on additional recruitment of joint organizations in 2027\n• Additional admission fee for 3 people is 20,000 won per person from March to November and 10,000 won per person from December to February.",
        ("briefing.recent_notice_text", "jp"):
            "12月のグリーンフィーと2027年団体追加募集のお知らせが掲載されています。\n• 12月グリーンフィー案内\n• 2027年団体追加募集案内\n• 3人内蔵の追加料金は3～11月が1人2万ウォン、12～2月が1人1万ウォンです",
    },
    "kr-golf-0445": {
        ("briefing.recent_notice_text", "ko"):
            "12월 운영과 2인 라운드 예약 안내가 올라와 있어요\n• 유선 문의는 1월 6일부터 받아요",
        ("briefing.recent_notice_text", "en"):
            "December operation and two-player round booking notices are posted\n• Phone inquiries resume on 6 January",
        ("briefing.recent_notice_text", "jp"):
            "12月の運営と2人ラウンド予約の案内が掲載されています\n• 電話でのお問い合わせは1月6日から受け付けます",
    },
    # ── 가시 문구 ISO 날짜 ──────────────────────────────────────────────────
    "kr-golf-0251": {
        ("fee.basis", "ko"): "2026.05.16 시행 1인·18홀 비회원 요금. 키오스크 결제 2,000원 할인",
        ("fee.basis", "en"): "Non-member rate per player for 18 holes in force from 2026.05.16. 2,000 won discount for kiosk payment.",
        ("fee.basis", "jp"): "2026.05.16施行の1名・18ホール非会員料金。キオスク決済で2,000ウォン割引",
    },
    "kr-golf-0252": {
        ("fee.basis", "ko"):
            "• 월별 정상 그린피 범위: 3~6·9~11월 주중 188,000원 · 주말 247,000원(적용 연도 미표기)\n• 2026.11.01 공식 요금표도 188,000/247,000원",
        ("fee.basis", "en"):
            "• Monthly regular green fee range: Mar–Jun and Sep–Nov weekday 188,000 won · weekend 247,000 won (year not stated)\n• The official rate sheet of 2026.11.01 also lists 188,000/247,000 won",
        ("fee.basis", "jp"):
            "• 月別の通常グリーンフィ範囲：3〜6・9〜11月の平日188,000ウォン・週末247,000ウォン（適用年は未表記）\n• 2026.11.01の公式料金表も188,000／247,000ウォン",
    },
    # ── 부대시설 문구의 채널 브랜드 ─────────────────────────────────────────
    "kr-golf-0408": {
        ("facilities.other.value", "ko"): "조인 라운드(개인 팀 합류)를 운영해요",
        ("facilities.other.value", "en"): "Join rounds that pair individual players are available",
        ("facilities.other.value", "jp"): "個人同士でチームを組むジョインラウンドを運営しています",
    },
    # ── fee.basis 의 수집 채널명 ────────────────────────────────────────────
    "kr-golf-0082": {
        ("fee.basis", "ko"): "1인·18홀 비회원, 공식 요금표의 2026년 10월 적용가(최저~최고 범위의 하한을 값으로 기재)",
        ("fee.basis", "en"): "Per player, 18 holes, non-member; October 2026 rate from the official price list (the lower bound of the lowest–highest range is shown as the value)",
        ("fee.basis", "jp"): "1名・18ホール非会員、公式料金表の2026年10月適用価格（最低〜最高範囲の下限を値として記載）",
    },
    "kr-golf-0277": {
        ("fee.basis", "ko"): "각 구장 공식 요금표의 공시정상가 범위(2026년 10월 기준). 요일·시간대·계절별 차등이라 최저~최고로 표기",
        ("fee.basis", "en"): "Range of published regular rates from each course's official fee table (October 2026). Rates differ by day, time slot and season, so they are shown as lowest to highest",
        ("fee.basis", "jp"): "各ゴルフ場の公式料金表の公示正規料金の範囲（2026年10月基準）。曜日・時間帯・季節で異なるため最低〜最高で表記",
    },
    "kr-golf-0365": {
        ("fee.basis", "ko"): "1인·18홀 비회원, 공식 요금표의 2026년 10월 적용가(최저~최고 범위의 하한을 값으로 기재)",
        ("fee.basis", "en"): "Per person, 18 holes, non-member, the rate applied in October 2026 from the official fee table (the lower end of the range is entered as the value)",
        ("fee.basis", "jp"): "1人・18ホールのビジター、公式料金表の2026年10月適用価格（範囲の下限を値として記載）",
    },
    "kr-golf-0371": {
        ("fee.basis", "ko"): "1인·18홀 비회원, 공식 요금표의 2026년 10월 적용가(최저~최고 범위의 하한을 값으로 기재)",
        ("fee.basis", "en"): "Per person, 18 holes, non-member, the rate applied in October 2026 from the official fee table (the lower end of the range is entered as the value)",
        ("fee.basis", "jp"): "1人・18ホールのビジター、公式料金表の2026年10月適用価格（範囲の下限を値として記載）",
    },
}

# 공지 제목의 채널 브랜드 제거 — notices[0] 이 같은 제목인 구장만
NOTICE_BRAND_IDS = [
    "kr-golf-0021", "kr-golf-0032", "kr-golf-0068", "kr-golf-0123", "kr-golf-0124",
]
NOTICE_BRAND_TITLE = {
    "ko": "골프장 예약·부킹 고객 서비스 안내",
    "en": "Customer services for golf and tee-time bookings",
    "jp": "ゴルフ場予約・ブッキングの顧客サービス案内",
}
OLD_BRAND_TITLE = "골프장 예약, 부킹 등 대 고객 서비스(직영 골프장 및 티스캐너 서비스)"

EN_FEE_OLD = "Customer services for golf bookings and tee-time reservations (directly operated courses and the TeeScanner service)"
JP_FEE_OLD = "ゴルフ場予約・ブッキングなどの顧客サービス（直営ゴルフ場およびティースキャナーサービス）"


def get_node(course: dict, locale: str) -> dict:
    if locale == "ko":
        return course
    return course["i18n"][locale]


def set_path(node: dict, path: str, value: object) -> bool:
    keys = path.split(".")
    cur = node
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    if cur.get(keys[-1]) == value:
        return False
    cur[keys[-1]] = value
    return True


def fix_lavie_urls(doc: dict) -> int:
    """라비에벨 공식 도메인 오타 정정 — lavieestbellegol**f**resort.com → …golf**n**resort.com.

    공지 목록·근거 링크가 깨진 도메인을 가리키고 있었다(2026-12-09 확인, 공식 사이트는 golfnresort).
    """
    bad = "lavieestbellegolfresort.com"
    good = "lavieestbellegolfnresort.com"
    n = 0

    def walk(node):
        nonlocal n
        if isinstance(node, dict):
            for k, v in node.items():
                if isinstance(v, str) and bad in v:
                    node[k] = v.replace(bad, good)
                    n += 1
                else:
                    walk(v)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                if isinstance(v, str) and bad in v:
                    node[i] = v.replace(bad, good)
                    n += 1
                else:
                    walk(v)

    for c in doc["courses"]:
        if c["course_id"] == "kr-golf-0445":
            walk(c)
    if n:
        print(f"라비에벨 도메인 정정 {n}건")
    return n


def fix_benest(doc: dict) -> int:
    """안성베네스트 두 시설의 요금 교차 오기 정정(공식 요금표 대조).

    공식 이용요금(베네스트골프 공지 1189·공식 요금표):
      - 안성베네스트G.C(0129) = 클래식(북↔서) 회원제 18홀. 비회원 게스트 주중 230,000·주말 290,000.
      - 일반대중홀(0130) = 챌린지 동코스(비회원 9홀). 그날 챌린지 요금의 1/2, 캐디 80,000·카트 50,000.
        12월(비수기) 챌린지 비회원 18홀 주중 210,000·주말 270,000 → 동코스 9홀 105,000·135,000.
    0129 의 관측 최저가 70,000/129,000 은 9홀(동코스·챌린지) 시세라 회원제 27홀 코스에 붙어 있었다 → 비움.
    0130 은 클래식 18홀 요금(230,000/290,000)이 그대로 들어와 있었다 → 동코스 9홀 요금으로 정정.
    """
    n = 0
    by = {c["course_id"]: c for c in doc["courses"]}

    c = by["kr-golf-0129"]
    m = c["fee"]["market"]
    for k in ("weekday_min", "weekend_min", "part1", "part2"):
        if m.get(k) is not None:
            m[k] = None
            n += 1
    m["source"] = None
    m["url"] = None
    m["checked_at"] = "2026-12-09"
    for loc, note in (
        ("ko", "회원제 코스라 공개 예약처에 4인 18홀 티타임이 없어 시세를 확인하지 못했어요."),
        ("en", "This is a members-only course with no four-player, 18-hole tee times on public booking channels, so no market price is available."),
        ("jp", "メンバーシップコースのため公開予約サイトに4人18ホールのティータイムがなく、相場を確認できていません。"),
    ):
        node = c if loc == "ko" else c["i18n"][loc]
        node["fee"]["market"]["note"] = note
        node["fee"]["market"]["source"] = None
    n += 1

    c = by["kr-golf-0130"]
    fee = c["fee"]
    fee.update({
        "holes": 9,
        "weekday": 105000,
        "weekend": 135000,
        "weekday_text": "105,000원 (동코스 9홀, 12월)",
        "weekend_text": "135,000원 (동코스 9홀, 12월)",
        "basis": "동코스 9홀은 그날 챌린지코스 요금의 1/2이에요. 12월 챌린지 비회원 요금(주중 210,000원·주말 270,000원)의 절반이라 주중 105,000원·주말 135,000원이고, 카트 50,000원·캐디 80,000원은 따로예요.",
        "as_of": "2026-12-09",
        "checked_at": "2026-12-09",
    })
    fee["cart"] = {"value": 50000, "text": "50,000원/팀 (동코스 9홀)"}
    fee["caddie"] = {"value": 80000, "text": "80,000원/팀 (동코스 9홀)", "none": False}
    for loc, note in (
        ("ko", "공개 예약처에 올라온 9홀 티타임 가운데 가장 싼 1인 그린피예요. 시간대에 따라 달라질 수 있어요."),
        ("en", "The lowest per-person green fee among 9-hole tee times listed on public booking channels. Prices can vary by time of day."),
        ("jp", "公開予約サイトに掲載されている9ホールのティータイムのうち、最も安い1人グリーンフィーです。時間帯によって変わることがあります。"),
    ):
        node = c if loc == "ko" else c["i18n"][loc]
        node["fee"]["market"]["note"] = note
    for loc, vals in (
        ("en", {
            "weekday_text": "KRW 105,000 (East course, 9 holes, December)",
            "weekend_text": "KRW 135,000 (East course, 9 holes, December)",
            "basis": "The 9-hole East course costs half the Challenge course rate for the day. At the December non-member Challenge rate (KRW 210,000 weekday, KRW 270,000 weekend) that is KRW 105,000 on weekdays and KRW 135,000 at weekends; the KRW 50,000 cart fee and KRW 80,000 caddie fee are separate.",
            "cart": {"text": "KRW 50,000 per team (East course, 9 holes)"},
            "caddie": {"text": "KRW 80,000 per team (East course, 9 holes)"},
        }),
        ("jp", {
            "weekday_text": "105,000ウォン（東コース9ホール・12月）",
            "weekend_text": "135,000ウォン（東コース9ホール・12月）",
            "basis": "東コース9ホールはその日のチャレンジコース料金の1/2です。12月のチャレンジビジター料金（平日210,000ウォン・週末270,000ウォン）の半額で、平日105,000ウォン・週末135,000ウォンです。カート50,000ウォン・キャディ80,000ウォンは別です。",
            "cart": {"text": "1チーム50,000ウォン（東コース9ホール）"},
            "caddie": {"text": "1チーム80,000ウォン（東コース9ホール）"},
        }),
    ):
        f = c["i18n"][loc]["fee"]
        f.update(vals)
    n += 1
    print("0129 관측 최저가 비움 · 0130 동코스 9홀 요금으로 정정")
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    n = 0

    # ── 묵은 공지 제거(KO/EN/JP 같은 인덱스) ────────────────────────────────
    for cid, needle in (
        ("kr-golf-0117", "9월 휴장 안내"),
        ("kr-golf-0479", "웰리힐리CC 동계 휴장 안내"),
        ("kr-golf-0497", "그린통기작업안내"),
        ("kr-golf-0497", "그린 통기작업안내"),
    ):
        course = by[cid]
        ko_items = (((course.get("briefing") or {}).get("notices") or {}).get("items") or [])
        idx = [i for i, it in enumerate(ko_items) if needle in (it.get("title") or "")]
        if not idx:
            continue
        for i in reversed(idx):
            del ko_items[i]
            for locale in ("en", "jp"):
                items = ((((course.get("i18n") or {}).get(locale, {}).get("briefing") or {}).get("notices") or {}).get("items"))
                if items and i < len(items):
                    del items[i]
            n += 1
            print(f"{cid} 공지 제거: {needle}")

    for cid, spec in MANUAL.items():
        course = by[cid]
        for (path, locale), value in spec.items():
            node = get_node(course, locale)
            if set_path(node, path, value):
                n += 1
                print(f"{cid} {locale} {path} 수정")

    for cid in NOTICE_BRAND_IDS:
        course = by[cid]
        for locale, old in (("ko", OLD_BRAND_TITLE), ("en", EN_FEE_OLD), ("jp", JP_FEE_OLD)):
            node = get_node(course, locale)
            items = (((node.get("briefing") or {}).get("notices") or {}).get("items") or [])
            hit = False
            for item in items:
                if item.get("title") == old:
                    item["title"] = NOTICE_BRAND_TITLE[locale]
                    hit = True
                    n += 1
            if not hit:
                print(f"{cid} {locale} 공지 제목 없음(이미 정리됨)")

    if args.apply:
        n += fix_lavie_urls(doc)
        n += fix_benest(doc)
    print(f"변경 {n}건", "(미리보기)" if not args.apply else "(반영)")
    if args.apply:
        with open(SOURCE, "w", encoding="utf-8") as fp:
            json.dump(doc, fp, ensure_ascii=False, indent=1)
            fp.write("\n")
        print("저장:", SOURCE)


if __name__ == "__main__":
    main()
