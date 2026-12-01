#!/usr/bin/env python3
"""2026-12-01 일일 패치 후처리 — 공개 문구에서 수집 출처 브랜드명·게시일 메타 걷어내기.

일일 패치(`all_540_daily_patch_20261201.json`)를 `apply_daily_patch.py` 로 병합한 뒤
`data/source/golf_courses_all_v29.json` 을 직접 고친다. 병합 스크립트는 값만 덮어쓰기
때문에, 화면에 그대로 나가는 문장에 남은 수집 흔적은 이 패스에서 정리한다.

정리 항목
  1) `fee.market.note` — 관측 최저가 사유 문장에 남은 채널 브랜드명(티픽골프장·카카오골프·
     티스캐너 / Teepick Golf·Kakao Golf·TeeScanner / ティーピックゴルフ·カカオゴルフ·
     ティースキャナー)을 '공개 예약 채널'로 바꾼다. 출처 이름은 관리자 모드에서만 보여 준다.
  2) `briefing.recent_notice_text` — 문장 끝에 붙은 `(2026-11-30 공지)` 같은 게시일 표기를
     뺀다(공지 목록이 이미 날짜를 보여 준다).
  3) `briefing.course_notes` — 문자열이 아니라 `{"value": ...}` 객체로 들어온 값을 문자열로
     편다(상세 페이지가 `text.trim` 에서 죽던 원인). 괄호 안 수집 메모도 함께 지운다.
  4) `briefing.alert.summary` — 날짜 표기를 `2026.12.21~2027.01.21` 꼴로 맞춘다.

사용
  python3 scripts/polish_daily_patch_2026_12_01.py           # 미리보기
  python3 scripts/polish_daily_patch_2026_12_01.py --apply   # 반영(뒤에 npm run data:build)
"""
from __future__ import annotations

import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# --- 1) 관측 최저가 사유 문장의 채널 브랜드명 ---------------------------------
# 긴 패턴을 먼저 지워야 '카카오골프·티스캐너' 같은 병기 표현이 어색하게 남지 않는다.
KO_NOTES: list[tuple[str, str]] = [
    ("인원(카카오골프·티스캐너)과 티픽골프장에서", "공개 예약 채널에서"),
    ("예약 채널(카카오골프·티스캐너 등)에", "공개 예약 채널에"),
    ("카카오골프예약과 골프존 티스캐너에 올라온", "공개 예약 채널에 올라온"),
    ("티픽 예약과 티픽골프장에 올라온", "공개 예약 채널에 올라온"),
    ("티픽 예약과 공개 예약 채널에 올라온", "공개 예약 채널에 올라온"),
    ("티픽골프장과 공개 예약 채널에", "공개 예약 채널에"),
    ("카카오골프·티스캐너에", "공개 예약 채널에"),
    ("카카오골프·티스캐너", "공개 예약 채널"),
    ("티픽골프장이 집계한", "공개 예약 채널을 모아 집계한"),
    ("티픽골프장에 올라온", "공개 예약 채널에 올라온"),
    ("평일은 티픽에 잡힌", "평일은 공개 예약 채널에 잡힌"),
    ("티픽은", "공개 예약 채널은"),
    ("티픽에", "공개 예약 채널에"),
    ("티픽골프장", "공개 예약 채널"),
    ("카카오골프예약", "공개 예약 채널"),
    ("골프존 티스캐너", "공개 예약 채널"),
    ("티픽", "공개 예약 채널"),
    # 위 치환 뒤 남는 겹말 정리
    ("공개 예약 채널과 공개 예약 채널", "공개 예약 채널"),
    ("공개 예약 채널(공개 예약 채널", "공개 예약 채널("),
]
EN_NOTES: list[tuple[str, str]] = [
    ("posted today on Teepick Golf and public booking channels",
     "posted today on public booking channels"),
    ("this week's tee times listed on Kakao Golf and TeeScanner",
     "this week's tee times listed on public booking channels"),
    ("across booking channels (Kakao Golf, Tscaner and others)",
     "across public booking channels"),
    ("compiled by Teepick Golf", "compiled across public booking channels"),
    ("The lowest price Teepick Golf shows", "The lowest price shown across public booking channels"),
    ("posted on Teepick Golf today", "posted on public booking channels today"),
    ("Teepick Golf", "public booking channels"),
]
JP_NOTES: list[tuple[str, str]] = [
    ("ティーピックゴルフと公開予約チャネルに掲載された", "公開予約チャネルに掲載された"),
    ("予約チャネル（カカオゴルフ・ティースキャナーなど）に掲載された", "公開予約チャネルに掲載された"),
    ("カカオゴルフとティースキャナーに掲載された", "公開予約チャネルに掲載された"),
    ("ティーピックゴルフが集計した", "公開予約チャネルを集計した"),
    ("ティーピックゴルフに", "公開予約チャネルに"),
    ("ティーピックゴルフ", "公開予約チャネル"),
]

BRAND = re.compile(r"티픽|카카오골프|티스캐너|Teepick|Kakao|Tscaner|TeeScanner|ティーピック|カカオゴルフ|ティースキャナー")

# --- 2) 공지 요약 끝의 게시일 표기 --------------------------------------------
NOTICE_DATE = re.compile(r"\s*\((?:19|20)\d{2}-\d{1,2}-\d{1,2}(?:\s*공지)?\)")

# --- 4) 알림 요약 날짜 표기 ---------------------------------------------------
SUM_DATE_RANGE = re.compile(r"^(\d{1,2})/(\d{1,2})~(\d{4})-(\d{2})-(\d{2})\s*(동계휴장|동절기 휴장)")


def fix_market_note(text: str, table: list[tuple[str, str]]) -> str:
    out = text
    for a, b in table:
        out = out.replace(a, b)
    return out


def norm_summary(text: str) -> str:
    m = SUM_DATE_RANGE.match(text)
    if not m:
        return text
    from_m, from_d, to_y, to_m, to_d, kind = m.groups()
    # 기준 연도는 period.from 이 들고 있지만 요약만 보고도 읽히게 2026 을 붙인다(12월 회차)
    return f"{kind} 확정 (2026.{int(from_m):02d}.{int(from_d):02d}~{to_y}.{to_m}.{to_d})"


# 구장별 손보정 — 원문 메모가 한 단어로 끊긴 값
OVERRIDES: dict[str, dict[str, str]] = {
    # 1987년 개장·설계(2026-11 요금·휴장 안내 원문) → 읽히는 문장으로
    "kr-golf-0516": {"briefing.course_notes": "1987년에 개장한 36홀 회원제 골프장이에요."},
}

# 렌탈 업체 `status` — 수집·게시 날짜 메타를 자연스러운 문장으로
RENTAL_STATUS: dict[str, str] = {
    "gangnamclub": "정상 영업해요. 요금표는 올해 4월에 올라온 내용이라 예약 전에 최신 요금을 전화로 확인하는 편이 좋아요.",
    "rentzone": "정상 영업해요. 최근에도 이용 후기가 올라왔고, 예약하면 재고와 일정을 확인한 뒤 확정을 알려 줘요.",
    "jejugolfrental": "공개 밴드는 계속 열려 있어요. 업체가 직접 올린 최근 글은 피팅 정보예요.",
}


def polish_rental(notes: list[str], apply: bool) -> None:
    path = os.path.join(ROOT, "data", "source", "rental_providers_detail.json")
    if not os.path.exists(path):
        return
    doc = json.load(open(path, encoding="utf-8"))
    dirty = False
    for p in doc.get("providers") or []:
        want = RENTAL_STATUS.get(p.get("id"))
        if want and p.get("status") != want:
            p["status"] = want
            notes.append(f"rental {p['id']}.status 날짜 표기")
            dirty = True
    if dirty and apply:
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(doc, fp, ensure_ascii=False, indent=1)
            fp.write("\n")



def apply_overrides(course: dict, notes: list[str]) -> None:
    for path, value in OVERRIDES.get(course["course_id"], {}).items():
        node = course
        keys = path.split(".")
        for k in keys[:-1]:
            node = node.setdefault(k, {})
        if node.get(keys[-1]) != value:
            node[keys[-1]] = value
            notes.append(f"{course['course_id']} {path} 손보정")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    notes: list[str] = []
    residual: list[str] = []

    for course in doc["courses"]:
        cid = course["course_id"]
        fee = course.get("fee") or {}
        market = fee.get("market") or {}
        note = market.get("note")
        if isinstance(note, str):
            fixed = fix_market_note(note, KO_NOTES)
            if fixed != note:
                market["note"] = fixed
                notes.append(f"{cid} fee.market.note")
            if BRAND.search(fixed):
                residual.append(f"{cid} KO {fixed[:60]}")

        i18n = course.get("i18n") or {}
        for lang, table in (("en", EN_NOTES), ("jp", JP_NOTES)):
            m = ((i18n.get(lang) or {}).get("fee") or {}).get("market") or {}
            n = m.get("note")
            if isinstance(n, str):
                fixed = fix_market_note(n, table)
                if fixed != n:
                    m["note"] = fixed
                    notes.append(f"{cid} i18n.{lang}.fee.market.note")
                if BRAND.search(fixed):
                    residual.append(f"{cid} {lang} {fixed[:60]}")

        br = course.get("briefing") or {}

        # 2) 공지 요약 게시일
        rn = br.get("recent_notice_text")
        if isinstance(rn, str):
            fixed = NOTICE_DATE.sub("", rn)
            if fixed != rn:
                br["recent_notice_text"] = fixed
                notes.append(f"{cid} briefing.recent_notice_text")
                for lang in ("en", "jp"):
                    tr = ((i18n.get(lang) or {}).get("briefing") or {}).get("recent_notice_text")
                    if isinstance(tr, str):
                        t2 = NOTICE_DATE.sub("", tr)
                        if t2 != tr:
                            i18n[lang]["briefing"]["recent_notice_text"] = t2
                            notes.append(f"{cid} i18n.{lang}.briefing.recent_notice_text")

        # 3) course_notes 객체 → 문자열
        cn = br.get("course_notes")
        if isinstance(cn, dict):
            value = cn.get("value") or cn.get("text") or cn.get("note") or ""
            br["course_notes"] = re.sub(r"\s*\([^()]*(?:원문|기준|확인|미확인)[^()]*\)", "", str(value)).strip()
            notes.append(f"{cid} briefing.course_notes 객체→문자열")
            for lang in ("en", "jp"):
                tcn = ((i18n.get(lang) or {}).get("briefing") or {}).get("course_notes")
                if isinstance(tcn, dict):
                    i18n[lang]["briefing"]["course_notes"] = str(tcn.get("value") or tcn.get("text") or "")

        # 4) 알림 요약 날짜 표기
        alert = br.get("alert")
        if isinstance(alert, dict) and isinstance(alert.get("summary"), str):
            fixed = norm_summary(alert["summary"])
            if fixed != alert["summary"]:
                alert["summary"] = fixed
                notes.append(f"{cid} briefing.alert.summary 날짜 표기")

        apply_overrides(course, notes)

    print(f"변경 {len(notes)}건")
    polish_rental(notes, args.apply)
    for n in notes[:40]:
        print(" ", n)
    if len(notes) > 40:
        print(f"  … 외 {len(notes) - 40}건")
    if residual:
        print(f"남은 브랜드 표기 {len(residual)}건")
        for r in residual[:10]:
            print("  !", r)

    if not args.apply:
        print("(미리보기 — --apply 로 반영)")
        return 0
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print(f"저장: {os.path.relpath(SOURCE, ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
