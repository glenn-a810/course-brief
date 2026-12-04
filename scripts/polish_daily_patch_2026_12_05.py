#!/usr/bin/env python3
"""2026-12-05 일일 패치 검수 후처리.

병합 뒤 전수 점검에서 확인한 문제만 고친다. 여러 번 실행해도 같은 결과가 되도록
현재 값을 확인하고 바꾼다.

1) 우리G.C(kr-golf-0310) — 알림 카드가 이미 '12월 7일 12:30 이후 부분 휴장'을
   말하는데 '최근 공지' 요약에도 같은 일정이 한 번 더 적혀 있었다. 요약에서는
   휴장 문구를 빼고 12월 그린피·이벤트만 남긴다(KO/EN/JP).
2) 에스페란사(kr-golf-0487) — 공지 요약이 '새 공식 홈페이지는 확인되지 않아'
   같은 수집 상태를 사용자에게 말하고 있었다. 홈페이지 종료 사실과 전화 문의
   안내만 남긴다(KO/EN/JP).
3) 용평버치힐(kr-golf-0460) — 관측 최저가 사유 문구에 '11/29 관측치'
   (관측일 메타)와 '지금/현재' 상대시간이 남아 있어 관측 설명 + 휴장 사실로
   정리한다(KO/EN/JP). 관측일은 카드의 '관측' 줄이 따로 보여 준다.
4) 죽향CC(kr-golf-0015) — 공지 게시판에 고객 문의·예약오류·분실 글이 함께
   올라와 공지처럼 노출됐다. 2019~2021년 고객 글 9건을 목록에서 뺀다(공지가
   아니다). EN/JP 번역 배열은 같은 인덱스를 함께 뺀다.

실행: python3 scripts/polish_daily_patch_2026_12_05.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")


def get_node(course: dict, lang: str) -> dict:
    return course if lang == "ko" else course.setdefault("i18n", {}).setdefault(lang, {})


def set_path(node: dict, path: str, value) -> None:
    keys = path.split(".")
    cur = node
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    if value is None:
        cur.pop(keys[-1], None)
    else:
        cur[keys[-1]] = value


# 구장별 수동 교정 — (경로, 언어) → 새 값. None 은 블록 제거.
MANUAL: dict[str, dict[tuple[str, str], object]] = {
    # 알림 카드와 요약이 같은 부분 휴장 일정을 두 번 말한다 — 요약은 요금 소식만
    "kr-golf-0310": {
        ("briefing.recent_notice_text", "ko"): "12월 그린피와 이벤트 소식을 알렸어요\n• 9홀 기준 30,000~60,000원이고 카트비·캐디피는 따로예요",
        ("briefing.recent_notice_text", "en"): "December green fees and events were posted\n• Nine-hole rates are KRW 30,000–60,000, with cart and caddie fees separate",
        ("briefing.recent_notice_text", "jp"): "12月のグリーンフィーとイベントのお知らせを掲載しました\n• 9ホール基準30,000〜60,000ウォンで、カート代・キャディ代は別です",
    },
    # 수집 상태('확인되지 않아') 대신 사용자가 할 일을 적는다
    "kr-golf-0487": {
        ("briefing.recent_notice_text", "ko"): "기존 홈페이지는 2025.06.26 서비스가 종료됐어요\n• 예약과 요금은 전화로 문의해 주세요",
        ("briefing.recent_notice_text", "en"): "The previous website closed on 2025.06.26\n• For bookings and rates, please call the course",
        ("briefing.recent_notice_text", "jp"): "既存のホームページは2025.06.26にサービスを終了しました\n• 予約と料金はお電話でお問い合わせください",
    },
    # 관측일 메타·상대시간 제거
    "kr-golf-0460": {
        ("fee.market.note", "ko"): "공개 예약 채널에 표시된 최근 관측 최저가예요. 이번 조회에서는 새 티타임이 없었어요. 동계휴장 중이라 실제 예약은 어려워요.",
        ("fee.market.note", "en"): "This is the latest observed low price shown on public booking channels. No new tee times came up in this check. The course is closed for the winter, so booking is not possible.",
        ("fee.market.note", "jp"): "公開予約チャネルに表示された直近の観測最安値です。今回の確認では新しいティータイムがありませんでした。冬季休場中のため、実際の予約はできません。",
    },
}

# 공지 게시판에 섞여 들어온 고객 문의 글 — 공지가 아니므로 목록에서 뺀다.
# 같은 인덱스의 EN/JP 번역도 함께 뺀다.
JUNK_NOTICE_TITLES = {
    "kr-golf-0015": {
        "예약불공정 수정요청",
        "예약오류로 인한 취소 요청",
        "인터넷 예약 질문",
        "2인 라운드 진행여부 문의드려요.",
        "예약을 실수로 내일로 잘못했어요. 변경요망해요.",
        "시계를 찾아요.(남자분 2020년 7월 26일 102번 락카 사용하신분)[1]",
        "예약오류",
        "명예의전당 등재요청.",
        "예약오류[1]",
    },
}


def fix_en_none_closed_days(doc: dict) -> list:
    """EN 휴장일이 'None'으로 번역된 곳 — '없어요'를 직역한 흔적."""
    changed = []
    for c in doc["courses"]:
        node = ((c.get("i18n") or {}).get("en") or {}).get("facilities") or {}
        cd = node.get("closed_days")
        if not isinstance(cd, dict):
            continue
        v = cd.get("value")
        if isinstance(v, str) and v.strip().startswith("None"):
            cd["value"] = v.replace("None", "No regular closing days", 1)
            changed.append((c["course_id"], "en", "facilities.closed_days.value"))
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    changes: list = []

    for cid, spec in MANUAL.items():
        course = by[cid]
        for (path, lang), value in spec.items():
            node = get_node(course, lang)
            cur = node
            for k in path.split("."):
                cur = cur.get(k) if isinstance(cur, dict) else None
            if cur == value:
                continue
            set_path(node, path, value)
            changes.append((cid, lang, path))

    changes += fix_en_none_closed_days(doc)

    for cid, titles in JUNK_NOTICE_TITLES.items():
        course = by[cid]
        items = course.get("briefing", {}).get("notices", {}).get("items") or []
        keep_idx = [i for i, it in enumerate(items) if it.get("title") not in titles]
        if len(keep_idx) == len(items):
            continue
        drop = len(items) - len(keep_idx)
        course["briefing"]["notices"]["items"] = [items[i] for i in keep_idx]
        for lang in ("en", "jp"):
            node = course.get("i18n", {}).get(lang, {}).get("briefing", {}).get("notices", {})
            tr = node.get("items") or []
            if len(tr) == len(items):
                node["items"] = [tr[i] for i in keep_idx]
        changes.append((cid, "all", f"notices.items -{drop}"))

    for c in changes:
        print(" ", *c)
    print(f"변경 {len(changes)}건")
    if not args.apply:
        print("(미리보기 — --apply 로 반영. 반영 뒤 `npm run data:build`)")
        return 0
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("saved", SOURCE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
