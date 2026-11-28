#!/usr/bin/env python3
"""2026-11-29 일일 패치 검수 후처리 — 노출 문구 정리.

일일 패치를 병합한 뒤 검수에서 걸린 것만 손본다(원문 근거·evidence·raw 는 건드리지 않는다).
  1) 출처·수집 채널 메타가 노출 문구에 남은 곳(예약 앱 이름, 3자 자료, 정보 사이트 이름)
  2) '미확인' 같은 빈칸 표시가 남은 노출 문구
  3) 기계 변환 흔적(조사·띄어쓰기, '(야간)으로 운영해요', '이벤트 1·2')
  4) 사실이 약해진 문장(단독 이용 불가 → 이용할 수 없어요)

실행: python3 scripts/polish_daily_patch_2026_11_29.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# 구장·필드 단위 교정 (검수에서 개별 확인한 문장)
EXPLICIT: dict[tuple[str, str], str] = {
    ("kr-golf-0197", "briefing.alert.summary"):
        "이번 시즌 동계휴장 공지는 아직 없어요 — 12~2월은 예약 전에 확인해 주세요",
    ("kr-golf-0242", "briefing.alert.detail"):
        "휴장 기간에는 라운드할 수 없어요.\n"
        "• 클럽하우스·락카·사우나 리모델링 공사는 2026-12-28~2027-02-28에 진행해요\n"
        "• 공사 일정에 따라 휴장 기간이 달라질 수 있어요",
    ("kr-golf-0478", "briefing.alert.detail"):
        "공식 공지사항과 예약 앱 공지로 임시휴장(2026-11-30~12-06)과 동계휴장(2026-12-07부터)이 안내돼 있어요. "
        "재개장 일정은 아직 확인하지 못했어요.",
    # 휴장 알림과 같은 공지를 한 번 더 요약하던 문장 — 알림과 중복이라 비운다
    ("kr-golf-0478", "briefing.recent_notice_text"): None,
    ("kr-golf-0466", "briefing.recent_notice_text"): None,
    ("kr-golf-0056", "fee.caddie.text"): "공식 요금표에 없어요(공개 정보 사이트 기준 140,000원)",
    ("kr-golf-0365", "fee.cart.text"): "5인승 전자유도식 카트를 써요. 요금은 공식 자료에 없어요",
    ("kr-golf-0377", "fee.caddie.text"): "공개 자료 기준 130,000원/팀이에요(공식 요금표에는 없어요)",
    ("kr-golf-0233", "cancel.notes"):
        "노캐디는 주중 일부 시간에 운영하는지 공식 안내가 없어요(예약은 홈페이지·예약처에서 해요)",
    ("kr-golf-0249", "cancel.notes"):
        "회원제와 퍼블릭 9홀을 별도로 운영해요. 정기 휴장·겨울 휴장은 별도 공지가 없어요"
        "(예약은 홈페이지 예약조회·취소에서 해요)",
    ("kr-golf-0256", "cancel.notes"):
        "예약 오픈 주기는 공식 안내에 없어요(홈페이지에서 실시간 예약으로 확인할 수 있어요)",
    ("kr-golf-0261", "cancel.notes"):
        "5인 라운드의 별도 카트·캐디 요금은 공식 안내에 없어요(예약은 홈페이지·예약처에서 해요)",
    ("kr-golf-0455", "fee.basis"):
        "O2리조트 공식 요금표는 18홀 기준으로만 게시했어요(2026-11-01). 9홀 퍼블릭 전용 요금은 공식 홈페이지에 없어요",
    ("kr-golf-0090", "cancel.open_cycle"):
        "플레이일 기준 4주 전부터 예약을 열어요(공식 홈페이지·예약 앱). 성수기 주말은 오픈 당일 조기 마감돼요",
    ("kr-golf-0244", "fee.weekday_text"):
        "월별 공지 변동제 — 2026-11-30~12/4 평일 70,000원~(예약 앱 실시간 기준)",
    ("kr-golf-0374", "ops.nocaddie.value"):
        "가능해요 — 일부 티타임은 노캐디로 운영해요(라이선스 소지자 조건)",
    ("kr-golf-0428", "fee.note"):
        "비회원 정상가 250,000원/290,000원·캐디 160,000원은 공개 자료 기준이에요\n"
        "• 캐디피는 자료에 따라 140,000원으로도 적혀 있어서 예약처에서 확인해 주세요",
    ("kr-golf-0430", "fee.note"):
        "시즌별 참고금액(공개 자료)과 실거래가 차이가 커요\n"
        "• 실제 결제가는 예약 화면 기준이에요\n"
        "• 3~4인만 예약 가능해요(2인 불가)",
    ("kr-golf-0435", "fee.note"):
        "비회원 정상가 250,000원/290,000원은 회원권·예약 공개 자료 기준이에요\n"
        "• 회원 동반 비회원 특별가는 월별로 운영해요",
    ("kr-golf-0436", "fee.note"):
        "노캐디 셀프 코스예요. 표시 그린피는 공개 요금표 기준이고 예약 화면 실시간 가격과 다를 수 있어요.",
    ("kr-golf-0456", "fee.note"):
        "700 G.C는 고정 요금표 없이 통합예약 실시간 그린피를 써요. 카트피는 공식 이용안내 표에 값이 없어 확인하지 못했어요"
        "(전달받은 100,000원은 공개 자료예요). 캐디 배정이 필수이고 3인은 4인 요금이에요.",
    ("kr-golf-0473", "fee.basis"):
        "회원 전용 코스라 비회원은 단독으로 이용할 수 없어요. 비회원은 같은 단지의 마스터스(대중제)를 이용해요",
    ("kr-golf-0473", "fee.note"):
        "회원 전용 코스라 비회원은 단독으로 이용할 수 없어요. 표시 요금은 회원권 안내자료 기준이고 공식 요금표는 비공개예요.",
    ("kr-golf-0353", "fee.basis"):
        "• 1인·18홀 비회원 기준이에요(2026-11-01 공식 요금표)\n"
        "• 대중제 9홀은 공개 요금을 확인하지 못했어요\n"
        "• 다른 정보 사이트에는 주중 180,000·주말 215,000원으로 적혀 있어요",
    ("kr-golf-0064", "fee.note"):
        "2026-10 공개된 요금 자료 기준 일반 주중(1인·18홀)이에요. 카트 100,000원·코스매니저 160,000원은 별도예요",
    ("kr-golf-0072", "fee.note"):
        "공식 요금안내에서 찾은 값이에요. 주중 140,000원·주말 179,000원이에요",
    ("kr-golf-0048", "briefing.recent_notice_text"):
        "최근 공지로 이런 내용이 올라와 있어요.\n"
        "• 2026년 연말 할인 이벤트 1·2차가 올라왔어요(2026-11-27)\n"
        "• 12월 요금 안내(12/7~12/31)도 게시됐어요(2026-11-16)",
    ("kr-golf-0428", "facilities.night.value"):
        "3부(야간) 운영을 마감했어요(2026-01-06~11-07, 11-13~11-14에 운영)",
    ("kr-golf-0428", "course.night_light"):
        "3부(야간) 운영을 마감했어요(2026-01-06~11-07, 11-13~11-14에 운영)",
    # 공지 확인일·공지 제목이 그대로 붙어 있던 알림 본문 — 사용자에게는 내용만 남긴다
    ("kr-golf-0059", "briefing.alert.detail"):
        "12월 21일(월) 하루 휴장해요. 다음 날부터는 정상 운영해요.",
    ("kr-golf-0097", "briefing.alert.detail"):
        "1월 4일(월)부터 24일(일)까지 21일간 휴장해요.",
    ("kr-golf-0109", "briefing.alert.detail"):
        "기상 상황에 따라 일정이 변동될 수 있고, 예약 오픈일은 추후 문자·공지로 안내해요.",
    ("kr-golf-0135", "briefing.alert.detail"):
        "클럽하우스 일부와 코스 내 카트 도로를 정비해요. 12월 7일(월)과 12/31~1/3도 휴장해요.",
    ("kr-golf-0509", "briefing.alert.detail"):
        "휴장 기간은 공지 본문 이미지로만 안내돼 일정을 확인하지 못했으니 예약 전에 공지를 확인해 주세요.",
}

# 화면에 나가는 필드에만 적용하는 일반 교정
GENERIC: list[tuple[re.Pattern, str]] = [
    (re.compile(r"^(?:야간)?(?:3부)?야간 3부로"), "야간 3부로"),          # '(야간)으로' 교정 잔여 형식
    (re.compile(r"(해요|예요|어요)·\s*"), r"\1 · "),                 # '운영해요· 사우나' → '운영해요 · 사우나'
    (re.compile(r"\((?:야간|3부)\)으로 운영해요"), "야간 3부로 운영해요"),
    (re.compile(r"\(3부\)으로 운영해요"), "3부로 운영해요"),
    (re.compile(r"예약처 확인 필요해요"), "예약처에서 확인해 주세요"),
]

VISIBLE = (
    "fee.note", "fee.basis", "fee.weekday_text", "fee.weekend_text",
    "cancel.open_cycle", "cancel.notes", "cancel.cancel_policy",
    "briefing.recent_notice_text", "briefing.course_notes",
    "briefing.alert.summary", "briefing.alert.detail",
    "course.course_names", "course.night_light", "course.membership_type",
    "rental.available", "rental.fee_text",
)


def get(doc, path):
    cur = doc
    for key in path.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return None
    return cur


def put(doc, path, value):
    keys = path.split(".")
    cur = doc
    for key in keys[:-1]:
        cur = cur[key]
    cur[keys[-1]] = value


def polish(course):
    changes = []
    for path in VISIBLE:
        val = get(course, path)
        if not isinstance(val, str):
            continue
        new = val
        for pat, rep in GENERIC:
            new = pat.sub(rep, new)
        if new != val:
            put(course, path, new)
            changes.append(path)
    for (cid, path), new in EXPLICIT.items():
        if course["course_id"] != cid:
            continue
        if get(course, path) != new:
            put(course, path, new)
            changes.append(path)
    # ops·facilities 타일 값
    for sec in ("ops", "facilities"):
        for key, holder in (course.get(sec) or {}).items():
            if not isinstance(holder, dict) or not isinstance(holder.get("value"), str):
                continue
            val = holder["value"]
            new = val
            for pat, rep in GENERIC:
                new = pat.sub(rep, new)
            if new != val:
                holder["value"] = new
                changes.append(f"{sec}.{key}.value")
    return changes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    touched = 0
    fields = 0
    for course in doc["courses"]:
        changes = polish(course)
        if changes:
            touched += 1
            fields += len(changes)
    print(f"교정 {touched}곳 · {fields}개 필드")
    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영)")
        return 0
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장 완료")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
