#!/usr/bin/env python3
"""2026-12-08 일일 패치 검수 후처리.

병합 뒤 공식 1차 출처와 대조해 확인한 문제, 그리고 화면에 그대로 나가는 문구·목록 문제만 고친다.
여러 번 실행해도 같은 결과가 되도록 현재 값을 확인하고 바꾼다.

1) 알림 카드와 '공지 요약'(recent_notice_text)이 같은 휴장 사실을 두 번 말하던 구장 — 요약에서
   휴장 문구를 빼고 남은 소식만 적는다(KO/EN/JP).
   캐슬파인(0159)·진양밸리(0241)·서서울(0202)·포천아도니스 대중(0218)·가산(0340)·페럼(0160)·
   파주(0208)·코스카(0242)
2) 관측 최저가 사유 문구가 사실과 다르게 바뀐 구장
   - 의령친환경(0375): 값이 없는데 '가장 싼 1인 그린피'라고 적혀 있었다. 공식 확인 결과 온라인
     예약처에 빈자리를 올리지 않는 골프장이라 시세가 없다 → 사유 문구 복원.
   - 벨라45 오너스(0473): 회원 전용 코스인데 같은 단지 마스터스(대중제, inwon k688)의 시세가
     그대로 들어와 있었다 → 값 비우고 사유 문구 복원(마스터스 시세는 0474에서 따로 본다).
3) 선리치(0308) 요금 라벨의 어색한 꼬리말('금요일 같은 요금'·'일요일 같은 요금') 정리(KO/EN/JP).
   공식 요금표(2026.12.01~)에서 1부는 월~금 50,000원, 토·공휴일·일요일 65,000원이다.
4) 공지 목록 정리(i18n 배열 인덱스 동기화)
   - 안성CC(0131): 명예의 전당(HonorList) 게시판이 섞여 회원 실명이 노출되고, 같은 공지가
     ' | 이벤트' 접미사만 다른 채 두 번 들어가 있었다 + 분실물 폐기 공지 제거.
   - 리베라(0226): 2021년 회원권 분양안내 제거.
   - 힐마루(0222): 갤러리 게시판(2018~2020 이벤트 사진) 7건 제거.
   - 지산(0181): 같은 제목이 두 번(날짜만 다름) 들어간 2쌍 중복 제거.
   - 순창CC(0493): 게시판에서 긁힌 제목('NEW 순창CC 예약은 온라인 예약으로 … 전화 예약 063-…')을
     읽을 수 있는 문장으로 다시 쓰고 요약도 해요체로 다듬는다.

실행: python3 scripts/polish_daily_patch_2026_12_08.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

MANUAL: dict[str, dict[tuple[str, str], object]] = {
    # ── 알림 ↔ 공지 요약 중복 정리 ───────────────────────────────────────────
    "kr-golf-0159": {
        ("briefing.recent_notice_text", "ko"): "2027년 연단체 모집을 안내하고 있어요",
        ("briefing.recent_notice_text", "en"): "The 2027 annual group recruitment is posted",
        ("briefing.recent_notice_text", "jp"): "2027年の団体募集を案内しています",
    },
    "kr-golf-0241": {
        ("briefing.recent_notice_text", "ko"): "동계 27홀 운영을 안내하고 있어요",
        ("briefing.recent_notice_text", "en"): "Winter operation of all 27 holes is posted",
        ("briefing.recent_notice_text", "jp"): "冬季27ホールの運営を案内しています",
    },
    "kr-golf-0202": {
        ("briefing.recent_notice_text", "ko"): "동절기 기간 메뉴 축소 운영을 안내해요",
        ("briefing.recent_notice_text", "en"): "Reduced menus for the winter period are posted",
        ("briefing.recent_notice_text", "jp"): "冬季期間のメニュー縮小運営を案内しています",
    },
    "kr-golf-0218": {
        ("briefing.recent_notice_text", "ko"): "12월 스팟 이벤트를 안내해요\n• 2027년 연단체 모집도 접수해요",
        ("briefing.recent_notice_text", "en"): "December spot events are posted\n• 2027 annual group recruitment is also open",
        ("briefing.recent_notice_text", "jp"): "12月のスポットイベントを案内しています\n• 2027年の団体募集も受け付けています",
    },
    "kr-golf-0340": {
        ("briefing.recent_notice_text", "ko"): "12월 그린피를 알렸어요",
        ("briefing.recent_notice_text", "en"): "The December green fees were announced",
        ("briefing.recent_notice_text", "jp"): "12月のグリーンフィーを案内しました",
    },
    "kr-golf-0160": {
        ("briefing.recent_notice_text", "ko"): "연단체 모집과 동절기 2인 플레이를 안내해요",
        ("briefing.recent_notice_text", "en"): "Annual group recruitment and winter two-player play are posted",
        ("briefing.recent_notice_text", "jp"): "団体募集と冬季2人プレーを案内しています",
    },
    "kr-golf-0208": {
        ("briefing.recent_notice_text", "ko"): "2027년 새해 운영 안내를 올렸어요",
        ("briefing.recent_notice_text", "en"): "New Year operating guidance for 2027 is posted",
        ("briefing.recent_notice_text", "jp"): "2027年の新年の運営案内を掲載しました",
    },
    "kr-golf-0242": {
        ("briefing.recent_notice_text", "ko"): "프로샵 위탁 운영 입찰공고를 안내해요",
        ("briefing.recent_notice_text", "en"): "A pro shop tender notice is posted",
        ("briefing.recent_notice_text", "jp"): "プロショップ委託運営の入札公告を案内しています",
    },
    # ── 관측 최저가 사유 문구 ───────────────────────────────────────────────
    "kr-golf-0375": {
        ("fee.market.note", "ko"): "온라인 예약처에 빈자리를 올리지 않아 공개된 티타임 시세가 없어요. 공식 홈페이지나 전화로 예약해 주세요.",
        ("fee.market.checked_at", "ko"): "2026-12-08",
    },
    "kr-golf-0473": {
        ("fee.market.weekday_min", "ko"): None,
        ("fee.market.weekend_min", "ko"): None,
        ("fee.market.source", "ko"): "확인된 부킹 시세 없음",
        ("fee.market.note", "ko"): "회원 전용 코스라 공개 예약처에 4인 18홀 최저가가 없어요. 같은 단지의 마스터스(대중제) 시세는 따로 볼 수 있어요.",
        ("fee.market.checked_at", "ko"): "2026-12-08",
    },
    # ── 선리치 요금 라벨 ───────────────────────────────────────────────────
    "kr-golf-0308": {
        ("fee.weekday_text", "ko"): "50,000원 (월~금, 18홀 1부 07:30 이전)",
        ("fee.weekend_text", "ko"): "65,000원 (토·공휴일·일요일, 18홀 1부 07:30 이전)",
        ("fee.weekday_text", "en"): "KRW 50,000 (Mon–Fri, 18 holes, 1st period before 07:30)",
        ("fee.weekend_text", "en"): "KRW 65,000 (Sat, holidays and Sun, 18 holes, 1st period before 07:30)",
        ("fee.weekday_text", "jp"): "50,000ウォン（月〜金、18ホール、1部07:30以前）",
        ("fee.weekend_text", "jp"): "65,000ウォン（土・祝日・日曜、18ホール、1部07:30以前）",
    },
}

# 공지 목록에서 빼는 기준(구장별) — url 또는 제목으로 판별
NOTICE_DROP: dict[str, list[str]] = {
    "kr-golf-0131": ["HonorList", "분실물"],
    "kr-golf-0226": ["분양"],
    "kr-golf-0222": ["GalleryList"],
    # 2026년 추석(9월) 2인 플레이 안내 — 지난 일정인데 제목의 '휴장'이 잡혀
    # #/alerts 에 날짜 없는 휴장 행으로 남는다
    "kr-golf-0160": ["추석연휴 2인 플레이"],
}

# 같은 제목이 날짜만 다르게 중복된 구장
NOTICE_DEDUPE = ["kr-golf-0181", "kr-golf-0131"]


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


def read_path(node: dict, path: str):
    cur = node
    for k in path.split("."):
        cur = cur.get(k) if isinstance(cur, dict) else None
    return cur


def title_key(title: str) -> str:
    """' | 이벤트' 같은 게시판 접미사만 다른 중복을 같은 제목으로 본다."""
    t = title or ""
    t = re.sub(r"\s*\|.*$", "", t)
    return t.strip()


def filter_notices(course: dict) -> list[str]:
    cid = course["course_id"]
    drops = NOTICE_DROP.get(cid, [])
    items = (course["briefing"].get("notices") or {}).get("items") or []
    keep: list[int] = []
    seen: set[str] = set()
    # 같은 제목이 두 번이면 ' | 이벤트' 같은 접미사가 없는 쪽을 남긴다
    chosen: dict[str, int] = {}
    if cid in NOTICE_DEDUPE:
        for i, it in enumerate(items):
            blob = f"{it.get('title') or ''} {it.get('url') or ''}"
            if any(d in blob for d in drops):
                continue
            t = it.get("title") or ""
            k = title_key(t)
            if k not in chosen:
                chosen[k] = i
            elif t == k:
                chosen[k] = i
    for i, it in enumerate(items):
        blob = f"{it.get('title') or ''} {it.get('url') or ''}"
        if any(d in blob for d in drops):
            continue
        if cid in NOTICE_DEDUPE:
            k = title_key(it.get("title") or "")
            if k in seen or chosen.get(k) != i:
                continue
            seen.add(k)
        keep.append(i)
    langs = {}
    for lang in ("en", "jp"):
        node = (course.get("i18n", {}).get(lang, {}) or {}).get("briefing", {}) or {}
        arr = (node.get("notices") or {}).get("items")
        if isinstance(arr, list) and len(arr) == len(items):
            langs[lang] = arr
    return keep, langs, items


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
            if read_path(node, path) == value:
                continue
            set_path(node, path, value)
            changes.append((cid, lang, path))

    # 공지 목록 정리
    for cid in list(NOTICE_DROP) + NOTICE_DEDUPE:
        course = by[cid]
        keep, langs, items = filter_notices(course)
        if len(keep) == len(items):
            continue
        course["briefing"]["notices"]["items"] = [items[i] for i in keep]
        changes.append((cid, "ko", f"notices.items {len(items)}→{len(keep)}"))
        for lang, arr in langs.items():
            node = course["i18n"][lang]["briefing"]["notices"]
            node["items"] = [arr[i] for i in keep]
            changes.append((cid, lang, f"notices.items {len(arr)}→{len(keep)}"))

    # 순창CC 안내 문구
    c = by["kr-golf-0493"]
    new_title = "예약은 온라인과 전화로 받아요"
    items = c["briefing"]["notices"]["items"]
    if items and items[0].get("title") != new_title:
        items[0]["title"] = new_title
        changes.append(("kr-golf-0493", "ko", "notices.items[0].title"))
    rnt = "모든 티타임은 온라인이나 전화로 예약해요\n• 노캐디로 운영하고 카트비는 60,000원이에요\n• 인원별 그린피와 군민 할인이 적용돼요"
    if c["briefing"].get("recent_notice_text") != rnt:
        c["briefing"]["recent_notice_text"] = rnt
        changes.append(("kr-golf-0493", "ko", "briefing.recent_notice_text"))
        en = get_node(c, "en").setdefault("briefing", {})
        en["recent_notice_text"] = (
            "All tee times are booked online or by phone\n"
            "• The course runs without caddies and the cart fee is KRW 60,000\n"
            "• Green fees vary by group size, with a discount for county residents"
        )
        jp = get_node(c, "jp").setdefault("briefing", {})
        jp["recent_notice_text"] = (
            "すべてのティータイムはオンラインまたは電話で予約します\n"
            "• キャディなしで運営し、カート代は60,000ウォンです\n"
            "• 人数別のグリーンフィーと郡民割引が適用されます"
        )
        changes.append(("kr-golf-0493", "en/jp", "briefing.recent_notice_text"))

    for ch in changes:
        print(" ", *ch)
    print(f"변경 {len(changes)}건", "(미리보기)" if not args.apply else "(반영)")

    if args.apply:
        json.dump(doc, open(SOURCE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(SOURCE, "a", encoding="utf-8").write("\n")
        print("저장:", SOURCE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
