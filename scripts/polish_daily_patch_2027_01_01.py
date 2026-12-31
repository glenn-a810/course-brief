#!/usr/bin/env python3
"""2027-01-01 일일 패치 후처리 — 1차 출처 대조에서 확인된 정정.

  1) 만료 alert 해제(null) — apply_daily_patch.py 가 null 을 무시하므로 직접 제거:
     - kr-golf-0041 오시아노 (12월 휴장 종료, 공식 게시판에 연장·1월 공지 없음)
     - kr-golf-0129·0130 안성베네스트 (2026.12.21~12.31 동계휴장 종료, 재개 2027.01.01)
  2) kr-golf-0011 나주힐스 — 2027.01.01 05:35 수집 이후 공식 게시판에
     「2027년 1월 1일 금요일 임시휴장 안내!」(2027.01.01, no.3735, 제설작업) 신규 게시.
     공지 목록·휴장 태그·확정 alert(2027-01-01 하루, reopen 01-02) 추가(KO/EN/JP).
  3) kr-golf-0253 세레니티cc — inwon.kr k142(세레니티 강촌CC) 오귀속 → k218 정정에 맞춰
     시세 이력 2026-12-10~12-31(k142 기반) 제거 + corrections.json 등록.
  4) kr-golf-0194 비에이비스타골프장(회원제 41홀) — inwon.kr k87 은 같은 단지 대중제
     '비에이비스타(P) 18홀'(0195) 페이지라 오귀속 → 회원제 k86(비에이비스타CC 36홀)로
     교체. k86 은 공개 티타임이 없어 관측최저가·시세 이력(12-10~12-31) 비움 + corrections 등록.
  5) kr-golf-0141 양평TPC — 관측최저가 주중·주말 40,000원은 티업엔조이 4인 선결제 티
     (1인 선결제 10,000원·카트비 별도) 기준임을 note(KO/EN/JP)에 명시(타 채널 90,000원).
  6) kr-golf-0412 크라운CC — fee.basis 의 2026.10.31~12-31 프로모션 문구 제거하고
     공식 1월 요금안내(정상 160,000/200,000·할인 140,000/180,000)로 정리(KO/EN/JP).
  7) kr-golf-0348 거제뷰 — 1월 운영시간·요금 공지(17339) 기준으로 fee.weekday_text·
     weekend_text·basis·sources 갱신(12월 1부 06:30~08:57 → 1월 1부 07:33~09:33).
  8) kr-golf-0126 마에스트로 — alert.checked_at 2027-01-01 갱신(공식 게시판 최신 글 확인).
  9) kr-golf-0041 — market.note 의 '12월은 동계휴장' 이유가 기간 종료로 낡음 → 정리(KO/EN/JP).

    python3 scripts/polish_daily_patch_2027_01_01.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
MH_DIR = os.path.join(ROOT, "data", "v29", "market_price_history")

EXPIRED_ALERTS = ["kr-golf-0041", "kr-golf-0129", "kr-golf-0130"]

# ---- 0011 나주힐스: 2027-01-01 임시휴장 공지 ----
N_0011_KO = {"title": "2027년 1월 1일 금요일 임시휴장 안내!", "date": "2027-01-01",
             "url": "https://najuhills.com/board/notice/3735/"}
N_0011_EN = {"title": "Temporary closure on Friday 1 January 2027", "date": "2027-01-01"}
N_0011_JP = {"title": "2027年1月1日（金）臨時休業のご案内", "date": "2027-01-01"}
A_0011_KO = {
    "type": "closure", "level": "caution", "confirmed": True,
    "summary": "2027년 1월 1일(금)은 제설작업으로 임시 휴장해요",
    "detail": "2027년 1월 1일(금)은 제설작업으로 인해 임시 휴장해요.\n• 2027년 1월 2일(토)부터 정상 운영해요",
    "period": {"from": "2027-01-01", "to": "2027-01-01", "reopen": "2027-01-02"},
    "checked_at": "2027-01-01",
    "source_url": "https://najuhills.com/board/notice/3735/",
    "source_file": "공식 공지사항(2027년 1월 1일 금요일 임시휴장 안내, 2027.01.01)",
    "currently_closed": True,
}
A_0011_EN = {
    "summary": "Temporarily closed on Friday 1 January 2027 for snow removal",
    "detail": "The course is temporarily closed on Friday 1 January 2027 for snow removal.\n• It returns to normal operation from Saturday 2 January.",
}
A_0011_JP = {
    "summary": "2027年1月1日（金）は除雪作業のため臨時休業します",
    "detail": "2027年1月1日（金）は除雪作業のため臨時休業します。\n• 2027年1月2日（土）から通常営業します。",
}

# ---- 0194 비에이비스타골프장 (회원제) ----
NOTE_0194 = {
    "ko": "회원제 코스라 공개 예약처에 4인 18홀 티타임이 없어 시세를 확인하지 못했어요. 같은 단지의 대중제 코스 시세는 따로 볼 수 있어요.",
    "en": "This is a members-only course with no four-player, 18-hole tee times on public booking channels, so no market price is available. The public course in the same complex has its own price.",
    "jp": "メンバーシップコースのため公開予約サイトに4人18ホールのティータイムがなく、相場を確認できていません。同じ敷地内の大衆制コースの相場は別にご覧ください。",
}

# ---- 0141 양평TPC ----
NOTE_0141 = {
    "ko": ("공개 예약처에 올라온 4인 18홀 티타임 가운데 가장 싼 1인 그린피예요. "
           "2027.01.02~2027.01.08은 4인 선결제 티가 1인당 40,000원(1인 선결제 10,000원, 카트비 별도)이고 다른 예약 채널은 90,000원이에요. "
           "2027.01.09~2027.01.10은 90,000원, 2027.01.11~2027.01.14는 70,000원이에요. 시간대에 따라 달라질 수 있어요."),
    "en": ("The lowest per-person green fee among 4-player, 18-hole tee times listed on public booking channels. "
           "From 2027.01.02 to 2027.01.08 a four-player prepaid tee time is KRW 40,000 per player (KRW 10,000 prepaid per player, cart fee separate), while other booking channels show KRW 90,000. "
           "On 2027.01.09–2027.01.10 it is KRW 90,000, and from 2027.01.11 to 2027.01.14 it is KRW 70,000. Prices can vary by time of day."),
    "jp": ("公開予約サイトに掲載されている4人・18ホールのティータイムのうち、最も安い1人グリーンフィーです。"
           "2027.01.02〜2027.01.08は4人前払いのティーが1人あたり40,000ウォン（1人前払い10,000ウォン、カート代別途）で、他の予約チャネルは90,000ウォンです。"
           "2027.01.09〜2027.01.10は90,000ウォン、2027.01.11〜2027.01.14は70,000ウォンです。時間帯によって変わることがあります。"),
}

# ---- 0412 크라운CC ----
BASIS_0412 = {
    "ko": "1인·18홀·비회원. 기본요금(락카·샤워·세탁비닐·VAT) 포함\n• 공식 요금안내: 정상요금 주중 160,000원·주말 200,000원, 할인요금 주중 140,000원·주말 180,000원",
    "en": "1 person, 18 holes, non-member. Includes basic fee (locker, shower, laundry plastic, VAT)\n• Official fee page: regular weekdays KRW 160,000, weekends KRW 200,000; discounted weekdays KRW 140,000, weekends KRW 180,000",
    "jp": "1人・18ホール・非会員。基本料金（ロッカー・シャワー・洗濯ビニール・VAT）付き\n• 公式料金案内：通常料金 平日160,000ウォン・週末200,000ウォン、割引料金 平日140,000ウォン・週末180,000ウォン",
}

# ---- 0348 거제뷰 (2027년 1월 운영시간 및 이용요금 안내, 17339) ----
D_0348 = {
    "weekday_text": {"ko": "125,000원 (1월 주중 1·2부, 비회원 18홀)",
                     "en": "KRW 125,000 (January weekday first/second round, non-member 18 holes)",
                     "jp": "125,000ウォン（1月平日1・2部、非会員18ホール）"},
    "weekend_text": {"ko": "155,000원 (1월 토·일·공휴일, 비회원 18홀)",
                     "en": "KRW 155,000 (January Sat/Sun/holidays, non-member 18 holes)",
                     "jp": "155,000ウォン（1月土・日・祝日、非会員18ホール）"},
    "basis": {
        "ko": ("• 1인·18홀 비회원 기준이에요(2027년 1월 운영시간 및 이용요금 안내, 2026.12.14)\n"
               "• 1부 07:33~09:33 · 2부 11:30~14:04 · 3부 그린피는 공지사항을 참고해요\n"
               "• 주중 125,000원 · 토·일·공휴일 155,000원\n"
               "• 2027년 1월 1일(신정)은 공휴일 요금을 적용해요"),
        "en": ("• Per person, 18 holes, non-member (official January hours and fees notice, 14 December 2026)\n"
               "• First round 07:33–09:33 · second round 11:30–14:04 · third round green fee is posted on the notice board\n"
               "• Weekdays KRW 125,000 · Sat/Sun/holidays KRW 155,000\n"
               "• Holiday rates apply on 1 January 2027"),
        "jp": ("• 1人・18ホール・非会員基準です（2027年1月の営業時間・利用料金案内、2026.12.14）\n"
               "• 1部 07:33〜09:33・2部 11:30〜14:04・3部のグリーンフィーはお知らせをご確認ください\n"
               "• 平日125,000ウォン・土日祝155,000ウォン\n"
               "• 2027年1月1日（元日）は祝日料金が適用されます"),
    },
    "source_url": "https://www.geojeview.co.kr/customer/notice/17339",
    "source_entry": {"source": "수신 조사(공식·공개 예약정보)",
                     "url": "https://www.geojeview.co.kr/customer/notice/17339",
                     "checked_at": "2027-01-01(1월 운영시간 및 이용요금 안내)"},
}

# ---- 0041 오시아노 market.note ----
NOTE_0041 = {
    "ko": "오시아노는 파인비치골프링크스 안의 9홀 코스예요. 공개 예약처에는 같은 단지의 파인·비치 18홀 티타임만 올라와요. 그래서 오시아노 9홀 시세는 비워 두었어요.",
    "en": "Oceano is the 9-hole course inside Pine Beach Golf Links. Public booking channels list only the complex's Pine and Beach 18-hole tee times, so no market price is shown for the 9-hole Oceano course.",
    "jp": "オシアノはパインビーチゴルフリンクス内の9ホールコースです。公開予約サイトには同じ施設のパイン・ビーチ18ホールのティータイムしか掲載されないため、9ホールのオシアノの相場は空欄にしています。",
}

# ---- 0412 크라운CC briefing.course_notes 의 12월 프로모션 문장 제거 ----
CN_0412 = {
    "ko": "김학영 설계. 해발 60m 저지대 분지로 바람 영향이 적고, 제주에서 가장 낮아 눈이 와도 수 시간 안에 녹아 겨울 개장률이 가장 높음.",
    "en": "Designed by Hakyoung Kim. It is a low-lying basin 60m above sea level, so it is less affected by wind. It is the lowest in Jeju, so even if it snows, it melts within a few hours, so it has the highest winter opening rate.",
    "jp": "キム・ハクヨン設計。海抜60mの低地盆地で風の影響が少なく、済州で最も低く、雪が降っても数時間で溶け、冬の開場率が最も高い。",
}

BAD_DATES = [f"2026-12-{d:02d}" for d in range(10, 32)]  # 12-10 ~ 12-31 (k142 / k87 기반)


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

    # 2) 0011 나주힐스 1/1 임시휴장
    c = courses["kr-golf-0011"]
    b = c["briefing"]
    items = b["notices"]["items"]
    if not any(it.get("url") == N_0011_KO["url"] for it in items):
        items.insert(0, dict(N_0011_KO))
        log.append("0011 notices.items 맨 앞에 1/1 임시휴장 공지 추가")
    tags = b["notices"].setdefault("tags", {})
    titem = tags.setdefault("휴장", [])
    if not any(it.get("url") == N_0011_KO["url"] for it in titem):
        titem.insert(0, dict(N_0011_KO))
        log.append("0011 notices.tags.휴장 맨 앞에 1/1 임시휴장 추가")
    c["briefing"]["alert"] = dict(A_0011_KO)
    log.append("0011 briefing.alert 신설(2027-01-01 하루, reopen 2027-01-02)")
    for lang, item, alert in (("en", N_0011_EN, A_0011_EN), ("jp", N_0011_JP, A_0011_JP)):
        ib = c["i18n"][lang]["briefing"]
        sitems = ib["notices"]["items"]
        if not any(it.get("title") == item["title"] for it in sitems):
            sitems.insert(0, dict(item))
            log.append(f"0011 i18n.{lang}.notices.items 1/1 공지 추가")
        ib["alert"] = dict(alert)
        log.append(f"0011 i18n.{lang}.briefing.alert 신설")

    # 3) 0253 세레니티cc — 과거 이력 정리 대상 표시(시세 이력은 --apply 에서)
    c = courses["kr-golf-0253"]
    m = c["fee"]["market"]
    if m.get("url") != "https://inwon.kr/c/k218?d=2027-01-01":
        log.append(f"0253 url 이 k218 이 아님: {m.get('url')}")

    # 4) 0194 비에이비스타골프장 — k87 → k86, 관측최저가 비움
    c = courses["kr-golf-0194"]
    m = c["fee"]["market"]
    want_url = "https://inwon.kr/c/k86?d=2027-01-01"
    if m.get("url") != want_url:
        m["url"] = want_url
        log.append("0194 fee.market.url k87 → k86(회원제 비에이비스타CC)")
    if m.get("weekday_min") is not None:
        m["weekday_min"] = None
        log.append("0194 weekday_min 비움(k86 공개 티타임 없음)")
    if m.get("weekend_min") is not None:
        m["weekend_min"] = None
        log.append("0194 weekend_min 비움(k86 공개 티타임 없음)")
    if m.get("note") != NOTE_0194["ko"]:
        m["note"] = NOTE_0194["ko"]
        log.append("0194 fee.market.note(ko) 재작성")
    for lang in ("en", "jp"):
        mi = c["i18n"][lang]["fee"]["market"]
        if mi.get("note") != NOTE_0194[lang]:
            mi["note"] = NOTE_0194[lang]
            log.append(f"0194 fee.market.note({lang}) 재작성")

    # 5) 0141 양평TPC note
    c = courses["kr-golf-0141"]
    m = c["fee"]["market"]
    if m.get("note") != NOTE_0141["ko"]:
        m["note"] = NOTE_0141["ko"]
        log.append("0141 fee.market.note(ko) — 4인 선결제 40,000원·타 채널 90,000원 명시")
    for lang in ("en", "jp"):
        mi = c["i18n"][lang]["fee"]["market"]
        if mi.get("note") != NOTE_0141[lang]:
            mi["note"] = NOTE_0141[lang]
            log.append(f"0141 fee.market.note({lang}) 갱신")

    # 6) 0412 크라운CC fee.basis
    c = courses["kr-golf-0412"]
    if c["fee"].get("basis") != BASIS_0412["ko"]:
        c["fee"]["basis"] = BASIS_0412["ko"]
        log.append("0412 fee.basis(ko) — 12월 프로모션 문구 제거, 공식 1월 요금안내로 정리")
    for lang in ("en", "jp"):
        if c["i18n"][lang]["fee"].get("basis") != BASIS_0412[lang]:
            c["i18n"][lang]["fee"]["basis"] = BASIS_0412[lang]
            log.append(f"0412 fee.basis({lang}) 정리")

    # 7) 0348 거제뷰 — 1월 공지 기준
    c = courses["kr-golf-0348"]
    fee = c["fee"]
    if fee.get("weekday_text") != D_0348["weekday_text"]["ko"]:
        fee["weekday_text"] = D_0348["weekday_text"]["ko"]
        log.append("0348 weekday_text(ko) — 1월 기준")
    if fee.get("weekend_text") != D_0348["weekend_text"]["ko"]:
        fee["weekend_text"] = D_0348["weekend_text"]["ko"]
        log.append("0348 weekend_text(ko) — 1월 기준")
    if fee.get("basis") != D_0348["basis"]["ko"]:
        fee["basis"] = D_0348["basis"]["ko"]
        log.append("0348 fee.basis(ko) — 1월 운영시간(1부 07:33~09:33)으로 갱신")
    if fee.get("checked_at") != "2027-01-01":
        fee["checked_at"] = "2027-01-01"
        log.append("0348 fee.checked_at → 2027-01-01")
    if fee.get("source_url") != D_0348["source_url"]:
        fee["source_url"] = D_0348["source_url"]
        log.append("0348 fee.source_url → 1월 공지 17339")
    srcs = fee.setdefault("sources", [])
    if not any(s.get("url") == D_0348["source_url"] for s in srcs):
        srcs.append(dict(D_0348["source_entry"]))
        log.append("0348 fee.sources — 1월 공지 17339 추가")
    for lang in ("en", "jp"):
        f = c["i18n"][lang]["fee"]
        if f.get("weekday_text") != D_0348["weekday_text"][lang]:
            f["weekday_text"] = D_0348["weekday_text"][lang]
            log.append(f"0348 weekday_text({lang}) — 1월 기준")
        if f.get("weekend_text") != D_0348["weekend_text"][lang]:
            f["weekend_text"] = D_0348["weekend_text"][lang]
            log.append(f"0348 weekend_text({lang}) — 1월 기준")
        if f.get("basis") != D_0348["basis"][lang]:
            f["basis"] = D_0348["basis"][lang]
            log.append(f"0348 fee.basis({lang}) — 1월 기준")

    # 8) 0126 마에스트로 alert checked_at
    c = courses["kr-golf-0126"]
    a = c["briefing"].get("alert")
    if isinstance(a, dict) and a.get("checked_at") != "2027-01-01":
        a["checked_at"] = "2027-01-01"
        log.append("0126 alert.checked_at → 2027-01-01")

    # 9) 0041 market.note — 12월 이유 제거
    c = courses["kr-golf-0041"]
    m = c["fee"]["market"]
    if m.get("note") != NOTE_0041["ko"]:
        m["note"] = NOTE_0041["ko"]
        log.append("0041 fee.market.note(ko) — 12월 휴장 이유 제거")
    for lang in ("en", "jp"):
        mi = c["i18n"][lang]["fee"]["market"]
        if mi.get("note") != NOTE_0041[lang]:
            mi["note"] = NOTE_0041[lang]
            log.append(f"0041 fee.market.note({lang}) 정리")

    # 10) 0412 course_notes — 12월 프로모션 문장 제거
    c = courses["kr-golf-0412"]
    if c["briefing"].get("course_notes") != CN_0412["ko"]:
        c["briefing"]["course_notes"] = CN_0412["ko"]
        log.append("0412 briefing.course_notes(ko) — 12월 프로모션 문장 제거")
    for lang in ("en", "jp"):
        if c["i18n"][lang]["briefing"].get("course_notes") != CN_0412[lang]:
            c["i18n"][lang]["briefing"]["course_notes"] = CN_0412[lang]
            log.append(f"0412 briefing.course_notes({lang}) — 12월 프로모션 문장 제거")

    if apply_changes:
        with open(SOURCE, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write("\n")
        # 시세 이력 12-10~12-31: 0253·0194 오귀속 제거 + corrections 등록
        mh_path = os.path.join(MH_DIR, "2026-12.json")
        with open(mh_path, encoding="utf-8") as f:
            mh = json.load(f)
        for cid in ("kr-golf-0253", "kr-golf-0194"):
            removed = 0
            for day in BAD_DATES:
                if day in mh["days"] and cid in mh["days"][day]:
                    del mh["days"][day][cid]
                    removed += 1
            log.append(f"market_price_history 2026-12 {cid} 오귀속 {removed}일 제거")
        by_day = {d: len(mh["days"][d]) for d in sorted(mh["days"])}
        mh["dataset"]["counts"] = {
            "days": len(by_day),
            "courses": len({cid for d in mh["days"] for cid in mh["days"][d]}),
            "records": sum(by_day.values()),
            "by_day": by_day,
        }
        with open(mh_path, "w", encoding="utf-8") as f:
            json.dump(mh, f, ensure_ascii=False, separators=(",", ":"))
        cp = os.path.join(MH_DIR, "corrections.json")
        with open(cp, encoding="utf-8") as f:
            corr = json.load(f)
        changed = False
        if not any(r.get("course_id") == "kr-golf-0253" for r in corr["removed"]):
            corr["removed"].append({
                "course_id": "kr-golf-0253",
                "name": "세레니티cc",
                "dates": BAD_DATES,
                "reason": "inwon.kr k142(세레니티 강촌CC) 오귀속 — 충북 청주 세레니티cc 페이지는 k218(세레니티CC)",
                "fixed_on": "2027-01-01",
            })
            changed = True
            log.append("corrections.json 0253 오귀속 기간 등록")
        if not any(r.get("course_id") == "kr-golf-0194" for r in corr["removed"]):
            corr["removed"].append({
                "course_id": "kr-golf-0194",
                "name": "비에이비스타골프장",
                "dates": BAD_DATES,
                "reason": "inwon.kr k87(비에이비스타(P) 대중형 18홀 = 0195 페이지) 오귀속 — 회원제 0194는 k86(비에이비스타CC, 공개 티타임 없음)",
                "fixed_on": "2027-01-01",
            })
            changed = True
            log.append("corrections.json 0194 오귀속 기간 등록")
        if changed:
            corr["dataset"]["updated_at"] = "2027-01-01T08:00:00+09:00"
            with open(cp, "w", encoding="utf-8") as f:
                json.dump(corr, f, ensure_ascii=False, indent=1)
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
