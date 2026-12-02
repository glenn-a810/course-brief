#!/usr/bin/env python3
"""2026-12-03 일일 패치 검수 후처리.

병합 뒤 화면에서 확인한 문제만 고친다. 실행은 여러 번 해도 같은 결과가 되도록
(이미 고친 값은 건너뛰도록) 현재 값을 확인하고 바꾼다.

1) 알림 카드와 '공지 요약'(recent_notice_text)이 같은 사실을 두 번 말하는 구장
   — 중복 불릿을 빼거나, 알림이 이미 다 담고 있으면 요약 블록을 없앤다(KO/EN/JP 동시).
2) 알림 표기 통일 — 트리니티 동계휴장 기간 표기(2027.02.26), 지산 회원제 문장.
3) 가시 문구의 게시일 메타·문체 — 익산 `fee.basis`(2026-11-27 게시 → 해요체),
   플라자 레스토랑 요약의 어색한 괄호 표기, 센테리움 요약이 공지 목록에 없는
   '1월 그린피'를 말하던 것.

실행: python3 scripts/polish_daily_patch_2026_12_03.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

KEEP = object()  # 값 유지 표시


def summary(course: dict, lang: str):
    if lang == "ko":
        return course.get("briefing", {}).get("recent_notice_text")
    return ((course.get("i18n", {}).get(lang, {}).get("briefing", {}) or {})
            .get("recent_notice_text"))


def set_summary(course: dict, lang: str, value) -> None:
    if lang == "ko":
        course.setdefault("briefing", {})["recent_notice_text"] = value
    else:
        node = course.setdefault("i18n", {}).setdefault(lang, {})
        node.setdefault("briefing", {})["recent_notice_text"] = value


def set_basis(course: dict, lang: str, value: str) -> None:
    if lang == "ko":
        course.setdefault("fee", {})["basis"] = value
    else:
        node = course.setdefault("i18n", {}).setdefault(lang, {})
        node.setdefault("fee", {})["basis"] = value


def set_alert(course: dict, lang: str, key: str, value: str) -> None:
    if lang == "ko":
        course.setdefault("briefing", {}).setdefault("alert", {})[key] = value
    else:
        node = course.setdefault("i18n", {}).setdefault(lang, {})
        node.setdefault("briefing", {}).setdefault("alert", {})[key] = value


# 구장 id → {언어: 새 요약}  (None 은 요약 블록 제거)
NEW_SUMMARY: dict[str, dict[str, str | None]] = {
    # 알림(동계휴장)이 이미 기간·개장일을 말한다 — 요약에서 그 불릿만 뺀다
    "kr-golf-0135": {
        "ko": "최근 공지로 이런 내용이 올라와 있어요.\n• 12월 이용요금 안내가 게시됐어요. 주중 1부 180,000원·2부 190,000원이고 12월 14일부터는 단부제 170,000원이에요",
        "en": "Recent notices include:\n• December rates were posted: weekdays are KRW 180,000 for the first round and 190,000 for the second, and from December 14 a single-round rate of 170,000 applies",
        "jp": "最近のお知らせは次のとおりです。\n• 12月の料金案内が掲載されました。平日は1部180,000ウォン・2部190,000ウォン、12月14日からは1部制170,000ウォンです",
    },
    # 알림이 27홀 운영을 말한다 — 조건부 18홀 안내만 남긴다
    "kr-golf-0294": {
        "ko": "• 작업 코스에 따라 18홀(솔+라고)로 운영할 수 있어요",
        "en": "• It may run 18 holes (Sol + Lago) depending on the work",
        "jp": "• 作業内容により18ホール（Sol＋Lago）になる場合があります",
    },
    "kr-golf-0295": {
        "ko": "• 작업 코스에 따라 18홀(솔+라고)로 운영할 수 있어요",
        "en": "• It may run 18 holes (Sol + Lago) depending on the work",
        "jp": "• 作業内容により18ホール（Sol＋Lago）になる場合があります",
    },
    # 알림이 12월 23일 정비 휴장을 말한다 — 2인 플레이 안내만 남긴다
    "kr-golf-0299": {
        "ko": "• 12월 1일~13일에는 조인 없는 2인 플레이(9홀)를 유선으로 예약할 수 있어요",
        "en": "• Two-player 9-hole rounds without joining can be booked by phone from 1 to 13 December",
        "jp": "• 12月1日〜13日は組み合わせなしの2人プレー（9ホール）を電話で予約できます",
    },
    # 알림이 휴장일·노캐디 기간을 모두 담고 있다 — 요약 블록 제거
    "kr-golf-0301": {"ko": None, "en": None, "jp": None},
    # 알림이 주말 요금·스타트하우스를 말한다 — 주중 요금만 남긴다
    "kr-golf-0348": {
        "ko": "12월 운영시간과 요금을 알렸어요\n• 주중 그린피는 125,000원이에요",
        "en": "December hours and fees were posted\n• The weekday green fee is KRW 125,000",
        "jp": "12月の運営時間と料金を案内しました\n• 平日のグリーンフィーは125,000ウォンです",
    },
    # 알림이 단부제 시간을 말한다 — 12월 25일 요금만 남긴다
    "kr-golf-0366": {
        "ko": "12월 그린피와 단부제 운영 시간을 알렸어요\n• 12월 25일은 공휴일 요금이에요",
        "en": "December green fees and single-block hours were posted\n• Holiday rates apply on 25 December",
        "jp": "12月のグリーンフィーと単部制の時間を案内しました\n• 12月25日は祝日料金です",
    },
    # 알림(동계휴장 14일)이 기간·재개장·작업 내용을 모두 담고 있다 — 요약 블록 제거
    "kr-golf-0417": {"ko": None, "en": None, "jp": None},
    # 알림이 휴장 기간·개장일을 말한다 — 요약에서 그 불릿만 뺀다
    "kr-golf-0509": {
        "ko": "• 11/10부터 화요일에도 개장\n• 클럽 부대서비스 요금 안내",
        "en": "• Open on Tuesdays starting 11/10\n• Club incidental service fee information",
        "jp": "•11/10から火曜日にもオープン\n• クラブ付帯サービス料金案内",
    },
    # 공지 목록에 있는 것은 12월 그린피 안내뿐이다
    "kr-golf-0262": {
        "ko": "12월 그린피 안내를 공지했어요",
        "en": "The December green fees are posted.",
        "jp": "12月のグリーンフィーのお知らせを掲載しました。",
    },
    # 괄호 날짜 표기가 어색하다
    "kr-golf-0414": {
        "ko": "레스토랑(그릴)의 동절기 운영 안내를 공지했어요",
        "en": "The grill restaurant's winter operating hours have been posted.",
        "jp": "レストラン（グリル）の冬季営業案内を掲載しました。",
    },
}

NEW_BASIS: dict[str, dict[str, str]] = {
    # 가시 문구에 ISO 게시일과 평서문이 남아 있었다
    "kr-golf-0498": {
        "ko": "• 공식 12월 이용요금표 기준이에요\n• 18홀 1인 그린피예요",
        "en": "• Based on the official December rate table\n• 18-hole green fee per person",
        "jp": "• 公式の12月利用料金表に基づきます\n• 18ホール1人グリーンフィーです",
    },
}

NEW_ALERT: dict[str, dict[str, dict[str, str]]] = {
    # 동계휴장 기간 표기를 다른 구장과 같은 형식으로
    "kr-golf-0509": {"ko": {"summary": "동계 휴장이에요 (2026.12.26~2027.02.26)"},
                     "jp": {"summary": "冬季休場です（2026.12.26〜2027.02.26）"}},
    # '휴장 전인 11월 30일부터' → 문장 정리
    "kr-golf-0181": {"ko": {"detail": "11월 30일부터 휴장 전까지는 1부만 운영하고, 첫 티오프는 오전 9시나 9시 30분에 시작할 예정이에요.\n• 기상 여건에 따라 일정이 바뀔 수 있어요"}},
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    changes: list[str] = []

    for cid, langs in NEW_SUMMARY.items():
        course = by[cid]
        for lang, value in langs.items():
            if summary(course, lang) != value:
                set_summary(course, lang, value)
                changes.append(f"{cid}.recent_notice_text[{lang}]")

    for cid, langs in NEW_BASIS.items():
        course = by[cid]
        for lang, value in langs.items():
            cur = course["fee"].get("basis") if lang == "ko" else ((course.get("i18n", {}).get(lang, {}).get("fee", {}) or {}).get("basis"))
            if cur != value:
                set_basis(course, lang, value)
                changes.append(f"{cid}.fee.basis[{lang}]")

    for cid, langs in NEW_ALERT.items():
        course = by[cid]
        for lang, fields in langs.items():
            for key, value in fields.items():
                cur = (course.get("briefing", {}) if lang == "ko" else (course.get("i18n", {}).get(lang, {}).get("briefing", {}) or {}))
                cur = (cur.get("alert") or {}).get(key)
                if cur != value:
                    set_alert(course, lang, key, value)
                    changes.append(f"{cid}.alert.{key}[{lang}]")

    for c in changes:
        print(" ", c)
    print(f"변경 {len(changes)}건")
    if not args.apply:
        print("(미리보기 — --apply 로 반영, 반영 뒤 npm run data:build)")
        return 0

    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장 완료:", os.path.relpath(SOURCE, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
