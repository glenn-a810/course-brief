#!/usr/bin/env python3
"""2026-12-02 일일 패치 후처리 — 알림 중복·등급 정리와 노출 문구의 날짜 메타 제거.

일일 패치(`all_540_daily_patch_20261202.json`)를 `apply_daily_patch.py` 로 병합하고
렌탈 패치(`rental_providers_patched.json`)를 `apply_rental_providers_2026_11_30.py` 로
합친 뒤, `data/source` 를 직접 손본다.

정리 항목
  1) 알림(`briefing.alert`)과 공지 요약(`briefing.recent_notice_text`)이 같은 말을 두 번 하면
     요약 블록을 지운다(알림 카드가 기간·본문을 모두 들고 있다). 번역도 함께 지운다 —
     화면 언어 병합은 원문에 없는 키의 번역을 다시 붙이기 때문이다.
  2) 확정된 동계휴장 알림의 등급을 `closure` 로 맞춘다(다른 확정 휴장 30곳과 같은 표기).
  3) 노출 문구에 남은 `(2026-12-02 확인)` 같은 수집·확인 날짜 메타를 걷어낸다.

사용
  python3 scripts/polish_daily_patch_2026_12_02.py           # 미리보기
  python3 scripts/polish_daily_patch_2026_12_02.py --apply   # 반영(뒤에 npm run data:build)
"""
from __future__ import annotations

import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
RENTAL = os.path.join(ROOT, "data", "source", "rental_providers_detail.json")

# 알림과 요약이 같은 말을 반복하는 구장 — 요약 블록을 지운다
DROP_SUMMARY = {"kr-golf-0289", "kr-golf-0290", "kr-golf-0440"}

# 확정 동계휴장인데 등급이 info 로 들어온 구장
LEVEL_CLOSURE = {"kr-golf-0289"}

# 패치가 `null` 로 비우라고 한 값 — 병합 스크립트는 null 을 '지우지 않음'으로 읽어 남겨 둔다.
#   설악프라자·하이원 주말 관측최저가는 정가의 두 배가 넘는 이상치라 비우기로 한 값이고,
#   벨라45 는 회원 전용 코스라 공개 예약 채널 최저가가 없다. 경주신라 third_party 는 긁힌 잔여 문자열.
NULL_PATHS: dict[str, list[str]] = {
    "kr-golf-0423": ["fee.market.weekend_min"],
    "kr-golf-0440": ["fee.market.weekend_min"],
    "kr-golf-0473": ["fee.market.weekday_min", "fee.market.weekend_min"],
    "kr-golf-0301": ["facilities.closed_days.third_party"],
}

DATE_META = re.compile(r"\s*\((?:19|20)\d{2}[-.]\d{1,2}[-.]\d{1,2}(?:\s*(?:확인|공지|기준|수집|조회))?\)")

# 공지 목록이 20건 → 최신 2건으로 줄었는데 번역은 20건짜리 배열이 남아 경로가 어긋났다.
# 공지 제목 번역은 원문 배열과 길이가 같아야 화면 언어 병합이 자리끼리 맞물린다.
NOTICE_I18N: dict[str, dict[str, list[str]]] = {
    "kr-golf-0310": {
        "en": ["December green fees and event notice",
               "SHOW ME THE MONEY event (November 2026 to February 2027)"],
        "jp": ["12月グリーンフィー＆イベント案内",
               "SHOW ME THE MONEYイベント（2026年11月〜2027年2月まで）"],
    },
}

RENTAL_CAUTION = {
    "cygolf": "홈페이지가 오늘도 열리지 않아요. 064-743-4208로 영업 여부와 재고를 확인해야 해요.",
}


def scrub(text: str) -> str:
    out = DATE_META.sub("", text)
    return re.sub(r"\s{2,}", " ", out).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    notes: list[str] = []

    for course in doc["courses"]:
        cid = course["course_id"]
        br = course.get("briefing") or {}
        i18n = course.get("i18n") or {}
        alert = br.get("alert") if isinstance(br.get("alert"), dict) else None

        # 1) 알림과 중복되는 공지 요약 제거
        if cid in DROP_SUMMARY and br.get("recent_notice_text"):
            br.pop("recent_notice_text", None)
            notes.append(f"{cid} recent_notice_text 중복 제거")
            for lang in ("en", "jp"):
                lb = (i18n.get(lang) or {}).get("briefing")
                if isinstance(lb, dict) and lb.pop("recent_notice_text", None) is not None:
                    notes.append(f"{cid} i18n.{lang}.recent_notice_text 중복 제거")

        # 2) 확정 휴장 알림 등급
        if cid in LEVEL_CLOSURE and alert and alert.get("level") != "closure":
            alert["level"] = "closure"
            notes.append(f"{cid} alert.level {alert.get('type')} → closure")

        # 2-b) 패치가 비우라고 한 값
        for path in NULL_PATHS.get(cid, []):
            node = course
            keys = path.split(".")
            for k in keys[:-1]:
                node = node.get(k) if isinstance(node, dict) else None
                if not isinstance(node, dict):
                    break
            if isinstance(node, dict) and node.get(keys[-1]) is not None:
                node[keys[-1]] = None
                notes.append(f"{cid} {path} 비움")

        # 2-c) 공지 목록 길이에 맞춘 제목 번역
        want_titles = NOTICE_I18N.get(cid)
        if want_titles:
            for lang, titles in want_titles.items():
                lb = (i18n.get(lang) or {}).get("briefing")
                if not isinstance(lb, dict):
                    continue
                notices = lb.setdefault("notices", {})
                if notices.get("items") != [{"title": t} for t in titles]:
                    notices["items"] = [{"title": t} for t in titles]
                    notes.append(f"{cid} i18n.{lang}.notices.items 길이 맞춤")

        # 3) 노출 문구의 날짜 메타
        for holder in (br, (course.get("facilities") or {})):
            for key in ("recent_notice_text", "course_notes"):
                v = holder.get(key)
                if isinstance(v, str):
                    fixed = scrub(v)
                    if fixed != v:
                        holder[key] = fixed
                        notes.append(f"{cid} {key} 날짜 메타")
        if alert:
            for key in ("summary", "detail"):
                v = alert.get(key)
                if isinstance(v, str):
                    fixed = scrub(v)
                    if fixed != v:
                        alert[key] = fixed
                        notes.append(f"{cid} alert.{key} 날짜 메타")

    # 렌탈 — 확인 날짜가 문장에 박힌 곳
    if os.path.exists(RENTAL):
        rental = json.load(open(RENTAL, encoding="utf-8"))
        for prov in rental.get("providers") or []:
            want = RENTAL_CAUTION.get(prov.get("id"))
            if want and prov.get("caution") != want:
                prov["caution"] = want
                notes.append(f"rental {prov['id']}.caution 날짜 메타")
        if args.apply:
            with open(RENTAL, "w", encoding="utf-8") as fp:
                json.dump(rental, fp, ensure_ascii=False, indent=1)
                fp.write("\n")

    print(f"변경 {len(notes)}건")
    for n in notes:
        print(" ", n)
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
