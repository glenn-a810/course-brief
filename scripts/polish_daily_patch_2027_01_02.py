#!/usr/bin/env python3
"""2027-01-02 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) 만료 alert 해제 — apply_daily_patch.py 가 null 을 무시하므로 직접 제거:
     - kr-golf-0241 진양밸리 (동계휴장 2026.12.28~2027.01.01 종료, 공식 게시판 연장 없음)
     - kr-golf-0494 OKCC (2027.01.01 신정 당일 휴장 종료, 1/2 연장·새 휴장 공지 없음)
  2) kr-golf-0011 나주힐스CC — 2027.01.02 06:22 수집 이후 공식 게시판에
     「1월 2일 토요일 임시휴장 안내!」(2027.01.02, no.3736, 제설작업) 신규 게시.
     1/1 휴장 alert(재개장 1/2)를 1/2 하루 closure 로 교체, 공지 목록·휴장 태그 추가(KO/EN/JP).
  3) kr-golf-0504 태인CC — 05:4x 수집 때 네이버 예약 14일 무응답으로 note 가
     '예약처 응답이 없어 확인하지 못했어요'였으나, 07:43 KST 재조회에서 네이버가 정상 응답
     (1/3 80,000 · 1/4~8·1/11~15 60,000 · 1/9~10 80,000, 1/2 카카오 90,000만) → note KO/EN/JP 재작성.
  4) kr-golf-0079 더골프골프장 — 공식(골프존카운티) 「더골프_27년 1월 그린피 안내」(2026.12.06) 이미지 확인.
     1월 공식 그린피로 fee 갱신(비회원 18홀 주중 76,000~121,000원·주말 76,000~141,000원) + 공지·recent 추가(KO/EN/JP).
  5) kr-golf-0083 울산골프장 — 공식 홈페이지 「2027년 1월 비사원 입장료 안내」(2026.12.31) 이미지 확인.
     1월 공식 입장료(주중 90,000~150,000원·주말·공휴일 130,000~200,000원, 정상가 172,000/220,000원,
     카트 100,000원·캐디 1·2부 140,000원·3부 150,000원) → fee·공지·recent 갱신(KO/EN/JP).

    python3 scripts/polish_daily_patch_2027_01_02.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

EXPIRED_ALERTS = ["kr-golf-0241", "kr-golf-0494"]

# ---- 0011 나주힐스: 2027-01-02(토) 제설 임시휴장 공지 (no.3736) ----
N_0011_KO = {"title": "1월 2일 토요일 임시휴장 안내!", "date": "2027-01-02",
             "url": "https://najuhills.com/board/notice/3736/"}
N_0011_EN = {"title": "Temporary closure on Saturday 2 January 2027", "date": "2027-01-02"}
N_0011_JP = {"title": "2027年1月2日（土）臨時休業のご案内", "date": "2027-01-02"}
A_0011_KO = {
    "type": "closure", "level": "caution", "confirmed": True,
    "summary": "2027년 1월 2일(토)은 제설작업으로 임시 휴장해요",
    "detail": "2027년 1월 2일(토)은 제설작업으로 인해 임시 휴장해요.\n• 재개장 일정은 아직 안내되지 않았어요",
    "period": {"from": "2027-01-02", "to": "2027-01-02", "reopen": None},
    "checked_at": "2027-01-02",
    "source_url": "https://najuhills.com/board/notice/3736/",
    "source_file": "공식 공지사항(1월 2일 토요일 임시휴장 안내!, 2027.01.02)",
    "currently_closed": True,
}
A_0011_EN = {
    "summary": "Temporarily closed on Saturday 2 January 2027 for snow removal",
    "detail": "The course is temporarily closed on Saturday 2 January 2027 for snow removal.\n• No reopening date has been announced yet",
}
A_0011_JP = {
    "summary": "2027年1月2日（土）は除雪作業のため臨時休業します",
    "detail": "2027年1月2日（土）は除雪作業のため臨時休業します。\n• 再開日はまだ案内されていません。",
}

# ---- 0504 태인CC market.note (07:43 KST 네이버 예약 정상 응답 확인) ----
NOTE_0504 = {
    "ko": ("공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. 시간대에 따라 달라질 수 있어요. "
           "2027.01.04~2027.01.08과 2027.01.11~2027.01.15 평일 티타임이 1인당 60,000원, "
           "2027.01.03·2027.01.09·2027.01.10 주말 티타임이 1인당 80,000원이에요. "
           "2027.01.02는 카카오골프 티타임만 1인당 90,000원으로 올라와 있어요. "
           "공식 공지의 1월 이벤트 그린피(카트 포함)는 평일 1인당 80,000원, 주말 1인당 100,000원이에요."),
    "en": ("The lowest per-person green fee among 4-player, 18-hole tee times listed on public booking channels. Prices can vary by time of day. "
           "Weekday tee times from 2027.01.04 to 2027.01.08 and from 2027.01.11 to 2027.01.15 are KRW 60,000 per player, and weekend tee times on 2027.01.03, 2027.01.09 and 2027.01.10 are KRW 80,000 per player. "
           "On 2027.01.02 only a Kakao Golf tee time is listed, at KRW 90,000 per player. "
           "The official January event green fee (cart included) is KRW 80,000 per player on weekdays and KRW 100,000 per player on weekends."),
    "jp": ("公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。時間帯によって変わることがあります。"
           "2027.01.04〜2027.01.08と2027.01.11〜2027.01.15の平日ティータイムは1人あたり60,000ウォン、2027.01.03・2027.01.09・2027.01.10の週末ティータイムは1人あたり80,000ウォンです。"
           "2027.01.02はカカオゴルフのティータイムのみ1人あたり90,000ウォンで掲載されています。"
           "公式お知らせの1月イベントグリーンフィー（カート込み）は平日1人あたり80,000ウォン、週末1人あたり100,000ウォンです。"),
}

# ---- 0079 더골프골프장 — 골프존카운티 「더골프_27년 1월 그린피 안내」(2026.12.06) ----
URL_0079 = "https://www.golfzoncounty.com/golfclub/monthGreenfeeInfo?golfclubSeq=61&golfclubInfoTableSeq=829"
FEE_0079 = {
    "ko": {
        "weekday": 76000, "weekend": 76000,
        "weekday_text": ("1인당 76,000~121,000원 (2027년 1월 비회원 18홀, 월~금)\n"
                         "• 1부 월 86,000~96,000원 · 화~목 89,000~99,000원 · 금 89,000~99,000원\n"
                         "• 2부 월 106,000~116,000원 · 화~목 109,000~119,000원 · 금 116,000~121,000원\n"
                         "• 3부는 금요일만 운영하고 76,000~86,000원이에요"),
        "weekend_text": ("1인당 76,000~141,000원 (2027년 1월 토·일·공휴일 비회원 18홀)\n"
                         "• 1부 116,000~126,000원 · 2부 토·공휴일 141,000원, 일 136,000~141,000원\n"
                         "• 3부 76,000~86,000원이에요"),
        "basis": ("• 1인·18홀 비회원 기준이에요(골프존카운티 더골프 2027년 1월 그린피 안내, 2026.12.06)\n"
                  "• 카트비 팀당 100,000원, 캐디피 1·2·3부 팀당 150,000원은 별도예요\n"
                  "• 3부 스마일캐디는 팀당 100,000~120,000원이고 홈페이지·모바일 예약자는 5,000원 할인 쿠폰을 받아요\n"
                  "• 5인 플레이는 1·2부 일요일 선착순 4팀 한정이고 동성·전화 예약만 돼요(캐디피 팀당 200,000원)\n"
                  "• 3부는 금·토·일만 운영하고 2027.01.01(금) 신정은 공휴일 요금을 적용해요"),
    },
    "en": {
        "weekday_text": ("KRW 76,000–121,000 per player (January 2027, non-member 18 holes, Mon–Fri)\n"
                         "• 1st round: Mon KRW 86,000–96,000 · Tue–Thu KRW 89,000–99,000 · Fri KRW 89,000–99,000\n"
                         "• 2nd round: Mon KRW 106,000–116,000 · Tue–Thu KRW 109,000–119,000 · Fri KRW 116,000–121,000\n"
                         "• The 3rd round runs only on Fridays, KRW 76,000–86,000"),
        "weekend_text": ("KRW 76,000–141,000 per player (January 2027, Sat/Sun/holidays, non-member 18 holes)\n"
                         "• 1st round KRW 116,000–126,000 · 2nd round Sat/holidays KRW 141,000, Sun KRW 136,000–141,000\n"
                         "• 3rd round KRW 76,000–86,000"),
        "basis": ("• Per player, 18 holes, non-member (Golfzon County The Golf January 2027 green fee notice, 6 December 2026)\n"
                  "• Cart fee KRW 100,000 per team and caddie fee KRW 150,000 per team for the 1st to 3rd rounds are separate\n"
                  "• The 3rd-round smile caddie is KRW 100,000–120,000 per team, and website or mobile bookings get a KRW 5,000 discount coupon\n"
                  "• Five-player play is limited to the first four teams on Sundays in the 1st and 2nd rounds, same-gender players and phone booking only (caddie fee KRW 200,000 per team)\n"
                  "• The 3rd round runs Friday to Sunday only, and holiday rates apply on Friday 1 January 2027"),
    },
    "jp": {
        "weekday_text": ("1人あたり76,000〜121,000ウォン（2027年1月 非会員18ホール、月〜金）\n"
                         "• 1部 月86,000〜96,000ウォン・火〜木89,000〜99,000ウォン・金89,000〜99,000ウォン\n"
                         "• 2部 月106,000〜116,000ウォン・火〜木109,000〜119,000ウォン・金116,000〜121,000ウォン\n"
                         "• 3部は金曜のみ営業し76,000〜86,000ウォンです"),
        "weekend_text": ("1人あたり76,000〜141,000ウォン（2027年1月 土日祝 非会員18ホール）\n"
                         "• 1部 116,000〜126,000ウォン・2部 土祝141,000ウォン、日136,000〜141,000ウォン\n"
                         "• 3部 76,000〜86,000ウォンです"),
        "basis": ("• 1人・18ホール・非会員基準です（ゴルフゾンカウンティ ザ・ゴルフ 2027年1月グリーンフィー案内、2026.12.06）\n"
                  "• カート代1チーム100,000ウォン、キャディフィー1・2・3部1チーム150,000ウォンは別途です\n"
                  "• 3部スマイルキャディは1チーム100,000〜120,000ウォンで、ホームページ・モバイル予約者は5,000ウォン割引クーポンがもらえます\n"
                  "• 5名プレーは1・2部の日曜のみ先着4チーム限定で、同性・電話予約のみ可能です（キャディフィー1チーム200,000ウォン）\n"
                  "• 3部は金・土・日のみ営業し、2027年1月1日（金）元日は祝日料金が適用されます"),
    },
}
RECENT_0079 = {
    "ko": ("골프존카운티 더골프가 2027년 1월 그린피를 공지했어요\n"
           "• 1부 7시 이전 월 86,000원·화~금 89,000원·토·일·공휴일 116,000원이에요\n"
           "• 2부 12시 이전 월 116,000원·화~금 119,000~121,000원·토·일·공휴일 141,000원이에요\n"
           "• 카트비 팀당 100,000원, 캐디피 팀당 150,000원은 별도예요\n"
           "• 3부는 금·토·일만 운영하고 1/1(금) 신정은 공휴일 요금을 적용해요"),
    "en": ("Golfzon County The Golf posted its January 2027 green fees\n"
           "• 1st round before 7 o'clock: Mon KRW 86,000 · Tue–Fri KRW 89,000 · Sat/Sun/holidays KRW 116,000\n"
           "• 2nd round before 12 o'clock: Mon KRW 116,000 · Tue–Fri KRW 119,000–121,000 · Sat/Sun/holidays KRW 141,000\n"
           "• Cart fee KRW 100,000 per team and caddie fee KRW 150,000 per team are separate\n"
           "• The 3rd round runs Friday to Sunday only, and holiday rates apply on Friday 1 January"),
    "jp": ("ゴルフゾンカウンティ ザ・ゴルフが2027年1月のグリーンフィーをお知らせしました\n"
           "• 1部7時以前 月86,000ウォン・火〜金89,000ウォン・土日祝116,000ウォンです\n"
           "• 2部12時以前 月116,000ウォン・火〜金119,000〜121,000ウォン・土日祝141,000ウォンです\n"
           "• カート代1チーム100,000ウォン、キャディフィー1チーム150,000ウォンは別途です\n"
           "• 3部は金・土・日のみ営業し、1月1日（金）元日は祝日料金が適用されます"),
}
NOTICE_0079 = {
    "ko": {"title": "더골프_27년 1월 그린피 안내", "date": "2026-12-06", "url": URL_0079},
    "en": {"title": "The Golf - January 2027 green fee notice", "date": "2026-12-06"},
    "jp": {"title": "ザ・ゴルフ_2027年1月グリーンフィー案内", "date": "2026-12-06"},
}
SRC_0079 = {"source": "공식 1월 그린피 안내(이미지 확인)", "url": URL_0079, "checked_at": "2027-01-02"}

# ---- 0083 울산골프장 — 공식 「2027년 1월 비사원 입장료 안내」(2026.12.31) ----
URL_0083 = "https://www.ulsancc.co.kr/board/view_content.asp?idx=19289&bod_name=gongji"
FEE_0083 = {
    "ko": {
        "weekday": 90000, "weekend": 130000,
        "weekday_text": ("1인당 90,000~150,000원 (2027년 1월 비회원 18홀, 월~금)\n"
                         "• 1부 월 90,000~120,000원 · 화~금 100,000~130,000원\n"
                         "• 2부 월 110,000~140,000원 · 화~금 120,000~150,000원\n"
                         "• 정상가는 평일 172,000원이에요"),
        "weekend_text": ("1인당 130,000~200,000원 (2027년 1월 토·일·공휴일 비회원 18홀)\n"
                         "• 1부 130,000~160,000원 · 2부 150,000~200,000원\n"
                         "• 정상가는 220,000원이에요"),
        "basis": ("• 1인·18홀 비회원 기준이에요(2027년 1월 비사원 입장료 안내, 2026.12.31)\n"
                  "• 1부 07:00 이전은 월 90,000원·화~금 100,000원·토·일·공휴일 130,000원이고 08:01 이후는 월 120,000원·화~금 130,000원·토·일·공휴일 160,000원이에요\n"
                  "• 2부 12:00 이전은 월 140,000원·화~금 150,000원·토·일·공휴일 200,000원이고 13:01 이후는 월 110,000원·화~금 120,000원·토·일·공휴일 150,000원이에요\n"
                  "• 정상가는 평일 172,000원, 주말·공휴일 220,000원이에요\n"
                  "• 카트비 팀당 100,000원, 캐디피 1·2부 팀당 140,000원·3부 팀당 150,000원은 별도예요"),
        "cart": {"value": 100000, "text": "100,000원/팀", "unit": "per_team"},
        "caddie_text": "1·2부 팀당 140,000원 · 3부 팀당 150,000원",
    },
    "en": {
        "weekday_text": ("KRW 90,000–150,000 per player (January 2027, non-member 18 holes, Mon–Fri)\n"
                         "• 1st round Mon KRW 90,000–120,000 · Tue–Fri KRW 100,000–130,000\n"
                         "• 2nd round Mon KRW 110,000–140,000 · Tue–Fri KRW 120,000–150,000\n"
                         "• Regular weekday rate KRW 172,000"),
        "weekend_text": ("KRW 130,000–200,000 per player (January 2027, Sat/Sun/holidays, non-member 18 holes)\n"
                         "• 1st round KRW 130,000–160,000 · 2nd round KRW 150,000–200,000\n"
                         "• Regular weekend rate KRW 220,000"),
        "basis": ("• Per player, 18 holes, non-member (January 2027 non-member admission rates notice, 31 December 2026)\n"
                  "• 1st round before 07:00: Mon KRW 90,000 · Tue–Fri KRW 100,000 · Sat/Sun/holidays KRW 130,000; after 08:01: Mon KRW 120,000 · Tue–Fri KRW 130,000 · Sat/Sun/holidays KRW 160,000\n"
                  "• 2nd round before 12:00: Mon KRW 140,000 · Tue–Fri KRW 150,000 · Sat/Sun/holidays KRW 200,000; after 13:01: Mon KRW 110,000 · Tue–Fri KRW 120,000 · Sat/Sun/holidays KRW 150,000\n"
                  "• Regular rates are KRW 172,000 on weekdays and KRW 220,000 on weekends and holidays\n"
                  "• Cart fee KRW 100,000 per team and caddie fee KRW 140,000 per team for the 1st/2nd rounds (KRW 150,000 for the 3rd round) are separate"),
        "cart_text": "KRW 100,000 per team",
        "caddie_text": "KRW 140,000 per team for the 1st/2nd rounds, KRW 150,000 for the 3rd round",
    },
    "jp": {
        "weekday_text": ("1人あたり90,000〜150,000ウォン（2027年1月 非会員18ホール、月〜金）\n"
                         "• 1部 月90,000〜120,000ウォン・火〜金100,000〜130,000ウォン\n"
                         "• 2部 月110,000〜140,000ウォン・火〜金120,000〜150,000ウォン\n"
                         "• 通常料金は平日172,000ウォンです"),
        "weekend_text": ("1人あたり130,000〜200,000ウォン（2027年1月 土日祝 非会員18ホール）\n"
                         "• 1部 130,000〜160,000ウォン・2部 150,000〜200,000ウォン\n"
                         "• 通常料金は220,000ウォンです"),
        "basis": ("• 1人・18ホール・非会員基準です（2027年1月 非社員入場料案内、2026.12.31）\n"
                  "• 1部 07:00以前は月90,000ウォン・火〜金100,000ウォン・土日祝130,000ウォン、08:01以降は月120,000ウォン・火〜金130,000ウォン・土日祝160,000ウォンです\n"
                  "• 2部 12:00以前は月140,000ウォン・火〜金150,000ウォン・土日祝200,000ウォン、13:01以降は月110,000ウォン・火〜金120,000ウォン・土日祝150,000ウォンです\n"
                  "• 通常料金は平日172,000ウォン、週末・祝日220,000ウォンです\n"
                  "• カート代1チーム100,000ウォン、キャディフィー1・2部1チーム140,000ウォン・3部1チーム150,000ウォンは別途です"),
        "cart_text": "100,000ウォン/チーム",
        "caddie_text": "1・2部 1チーム140,000ウォン・3部 1チーム150,000ウォン",
    },
}
RECENT_0083 = {
    "ko": ("최근 공지로 이런 내용이 올라와 있어요.\n"
           "• 2027년 1월 비회원 입장료: 1부 월 90,000~120,000원·화~금 100,000~130,000원·토·일·공휴일 130,000~160,000원\n"
           "• 2부 월 110,000~140,000원·화~금 120,000~150,000원·토·일·공휴일 150,000~200,000원\n"
           "• 정상가는 평일 172,000원, 주말·공휴일 220,000원이에요\n"
           "• 카트비 팀당 100,000원, 캐디피 1·2부 팀당 140,000원(3부 150,000원) 별도\n"
           "• 평일 조조 비회원 입장객 조식 무료"),
    "en": ("Recent notices include:\n"
           "• January 2027 non-member admission fees: 1st round Mon KRW 90,000–120,000, Tue–Fri KRW 100,000–130,000, Sat/Sun/holidays KRW 130,000–160,000\n"
           "• 2nd round Mon KRW 110,000–140,000, Tue–Fri KRW 120,000–150,000, Sat/Sun/holidays KRW 150,000–200,000\n"
           "• Regular rates are KRW 172,000 on weekdays and KRW 220,000 on weekends and holidays\n"
           "• Cart fee KRW 100,000 per team and caddie fee KRW 140,000 per team for the 1st/2nd rounds (3rd round KRW 150,000), separate\n"
           "• Free breakfast for early-morning non-member guests on weekdays"),
    "jp": ("最近のお知らせにこんな内容が掲載されています。\n"
           "• 2027年1月 非会員入場料：1部 月90,000〜120,000ウォン・火〜金100,000〜130,000ウォン・土日祝130,000〜160,000ウォン\n"
           "• 2部 月110,000〜140,000ウォン・火〜金120,000〜150,000ウォン・土日祝150,000〜200,000ウォン\n"
           "• 通常料金は平日172,000ウォン、週末・祝日220,000ウォンです\n"
           "• カート代1チーム100,000ウォン、キャディフィー1・2部1チーム140,000ウォン（3部150,000ウォン）別途\n"
           "• 平日早朝の非会員入場客に朝食無料"),
}
NOTICE_0083 = {
    "ko": {"title": "2027년 1월 비사원 입장료 안내", "date": "2026-12-31", "url": URL_0083},
    "en": {"title": "January 2027 non-member admission rates", "date": "2026-12-31"},
    "jp": {"title": "2027年1月 非社員入場料案内", "date": "2026-12-31"},
}
SRC_0083 = {"source": "공식 1월 비사원 입장료 안내(이미지 확인)", "url": URL_0083, "checked_at": "2027-01-02"}


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 만료 alert 해제
    for cid in EXPIRED_ALERTS:
        c = courses[cid]
        if c["briefing"].get("alert") is not None:
            c["briefing"]["alert"] = None
            log.append(f"{cid[-4:]} briefing.alert 해제(만료)")
        for lang in ("en", "jp"):
            ib = c["i18n"][lang]["briefing"]
            if "alert" in ib:
                del ib["alert"]
                log.append(f"{cid[-4:]} i18n.{lang}.briefing.alert 삭제")

    # 2) 0011 나주힐스 1/2 임시휴장 (no.3736)
    c = courses["kr-golf-0011"]
    b = c["briefing"]
    items = b["notices"]["items"]
    if not any(it.get("url") == N_0011_KO["url"] for it in items):
        items.insert(0, dict(N_0011_KO))
        log.append("0011 notices.items 맨 앞에 1/2 임시휴장 공지 추가")
    tags = b["notices"].setdefault("tags", {})
    titem = tags.setdefault("휴장", [])
    if not any(it.get("url") == N_0011_KO["url"] for it in titem):
        titem.insert(0, dict(N_0011_KO))
        log.append("0011 notices.tags.휴장 맨 앞에 1/2 임시휴장 추가")
    c["briefing"]["alert"] = dict(A_0011_KO)
    log.append("0011 briefing.alert 교체(2027-01-02 하루 제설휴장, reopen 없음)")
    for lang, item, alert in (("en", N_0011_EN, A_0011_EN), ("jp", N_0011_JP, A_0011_JP)):
        ib = c["i18n"][lang]["briefing"]
        sitems = ib["notices"]["items"]
        if not any(it.get("title") == item["title"] for it in sitems):
            sitems.insert(0, dict(item))
            log.append(f"0011 i18n.{lang}.notices.items 1/2 공지 추가")
        ib["alert"] = dict(alert)
        log.append(f"0011 i18n.{lang}.briefing.alert 교체")

    # 3) 0504 태인CC note 재작성
    c = courses["kr-golf-0504"]
    m = c["fee"]["market"]
    if m.get("note") != NOTE_0504["ko"]:
        m["note"] = NOTE_0504["ko"]
        log.append("0504 fee.market.note(ko) — 네이버 예약 07:43 응답 기준으로 재작성")
    for lang in ("en", "jp"):
        mi = c["i18n"][lang]["fee"]["market"]
        if mi.get("note") != NOTE_0504[lang]:
            mi["note"] = NOTE_0504[lang]
            log.append(f"0504 fee.market.note({lang}) 재작성")

    # 4) 0079 더골프 1월 공식 그린피
    c = courses["kr-golf-0079"]
    fee = c["fee"]
    ko = FEE_0079["ko"]
    for key in ("weekday", "weekend", "weekday_text", "weekend_text", "basis"):
        if fee.get(key) != ko[key]:
            fee[key] = ko[key]
            log.append(f"0079 fee.{key} 갱신(2027년 1월 공식 → {str(ko[key])[:40]})")
    if fee.get("source_url") != URL_0079:
        fee["source_url"] = URL_0079
        log.append("0079 fee.source_url → 골프존카운티 1월 그린피 안내")
    if fee.get("checked_at") != "2027-01-02":
        fee["checked_at"] = "2027-01-02"
        log.append("0079 fee.checked_at → 2027-01-02")
    srcs = fee.setdefault("sources", [])
    if not any(isinstance(s, dict) and s.get("url") == URL_0079 for s in srcs):
        srcs.append(dict(SRC_0079))
        log.append("0079 fee.sources — 공식 1월 그린피 안내 추가")
    for lang in ("en", "jp"):
        f = c["i18n"][lang]["fee"]
        for key in ("weekday_text", "weekend_text", "basis"):
            if f.get(key) != FEE_0079[lang][key]:
                f[key] = FEE_0079[lang][key]
                log.append(f"0079 fee.{key}({lang}) 갱신")
    nb = c["briefing"]["notices"]
    if nb.get("url") is None:
        nb["url"] = "https://www.golfzoncounty.com/golfclub/monthGreenfee?golfclubSeq=61"
        log.append("0079 notices.url 설정(골프존카운티 더골프 월별 그린피)")
    if not any(it.get("url") == URL_0079 for it in nb["items"]):
        nb["items"].insert(0, dict(NOTICE_0079["ko"]))
        log.append("0079 notices.items 맨 앞에 1월 그린피 안내 추가")
    if c["briefing"].get("recent_notice_text") != RECENT_0079["ko"]:
        c["briefing"]["recent_notice_text"] = RECENT_0079["ko"]
        log.append("0079 recent_notice_text 설정(1월 그린피 안내)")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        nitems = (ib.get("notices") or {}).get("items")
        if nitems is None:
            ib["notices"] = {"items": []}
            nitems = ib["notices"]["items"]
        if not any(it.get("title") == NOTICE_0079[lang]["title"] for it in nitems):
            nitems.insert(0, dict(NOTICE_0079[lang]))
            log.append(f"0079 i18n.{lang}.briefing.notices.items 1월 공지 추가")
        if ib.get("recent_notice_text") != RECENT_0079[lang]:
            ib["recent_notice_text"] = RECENT_0079[lang]
            log.append(f"0079 i18n.{lang}.briefing.recent_notice_text 설정")

    # 5) 0083 울산골프장 1월 공식 입장료
    c = courses["kr-golf-0083"]
    fee = c["fee"]
    ko = FEE_0083["ko"]
    for key in ("weekday", "weekend", "weekday_text", "weekend_text", "basis"):
        if fee.get(key) != ko[key]:
            fee[key] = ko[key]
            log.append(f"0083 fee.{key} 갱신(2027년 1월 공식 → {str(ko[key])[:40]})")
    if fee.get("cart") != ko["cart"]:
        fee["cart"] = dict(ko["cart"])
        log.append("0083 fee.cart → 100,000원/팀 (2027년 1월 공식)")
    cad = fee.get("caddie") or {}
    if cad.get("text") != ko["caddie_text"]:
        cad["text"] = ko["caddie_text"]
        log.append("0083 fee.caddie.text — 1·2부 140,000원·3부 150,000원")
    if cad.get("url") != URL_0083:
        cad["url"] = URL_0083
        cad["source"] = "공식 비사원 입장료 안내"
        log.append("0083 fee.caddie.url → 공식 1월 공지")
    fee["caddie"] = cad
    if fee.get("source_url") != URL_0083:
        fee["source_url"] = URL_0083
        log.append("0083 fee.source_url → 공식 1월 비사원 입장료 안내")
    if fee.get("checked_at") != "2027-01-02":
        fee["checked_at"] = "2027-01-02"
        log.append("0083 fee.checked_at → 2027-01-02")
    srcs = fee.setdefault("sources", [])
    if not any(isinstance(s, dict) and s.get("url") == URL_0083 for s in srcs):
        srcs.append(dict(SRC_0083))
        log.append("0083 fee.sources — 공식 1월 입장료 안내 추가")
    for lang in ("en", "jp"):
        f = c["i18n"][lang]["fee"]
        for key in ("weekday_text", "weekend_text", "basis"):
            if f.get(key) != FEE_0083[lang][key]:
                f[key] = FEE_0083[lang][key]
                log.append(f"0083 fee.{key}({lang}) 갱신")
        if f.get("cart", {}).get("text") != FEE_0083[lang]["cart_text"]:
            f.setdefault("cart", {})["text"] = FEE_0083[lang]["cart_text"]
            log.append(f"0083 fee.cart.text({lang}) 갱신")
        if f.get("caddie", {}).get("text") != FEE_0083[lang]["caddie_text"]:
            f.setdefault("caddie", {})["text"] = FEE_0083[lang]["caddie_text"]
            log.append(f"0083 fee.caddie.text({lang}) 갱신")
    nb = c["briefing"]["notices"]
    if not any(it.get("url") == URL_0083 for it in nb["items"]):
        nb["items"].insert(0, dict(NOTICE_0083["ko"]))
        log.append("0083 notices.items 맨 앞에 1월 입장료 안내 추가")
    if c["briefing"].get("recent_notice_text") != RECENT_0083["ko"]:
        c["briefing"]["recent_notice_text"] = RECENT_0083["ko"]
        log.append("0083 recent_notice_text — 1월 입장료 안내로 갱신")
    for lang in ("en", "jp"):
        ib = c["i18n"][lang]["briefing"]
        nitems = ib["notices"]["items"]
        if not any(it.get("title") == NOTICE_0083[lang]["title"] for it in nitems):
            nitems.insert(0, dict(NOTICE_0083[lang]))
            log.append(f"0083 i18n.{lang}.briefing.notices.items 1월 공지 추가")
        if ib.get("recent_notice_text") != RECENT_0083[lang]:
            ib["recent_notice_text"] = RECENT_0083[lang]
            log.append(f"0083 i18n.{lang}.briefing.recent_notice_text 갱신")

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
