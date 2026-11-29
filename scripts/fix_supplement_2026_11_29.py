#!/usr/bin/env python3
"""2026-11-29 추가 보완 패치 검수 후 교정 — 원문에서 확인한 사실만 고친다.

심이슬 님 비서의 `all_540_supplement_patch_20261129.json` 을 `apply_daily_patch.py` 로
병합한 뒤, 검수에서 **원문 대조로 틀린 것이 확인된 항목**만 바로잡는다.

  1) kr-golf-0503 내장산골프&리조트 — `rental.full_set` 100,000 은 18홀 4인 카트
     대여료였다. 공식 요금표(`guide/golfInfo`)의 "클럽대여료 - 1set: 50,000원,
     1개: 10,000원" 으로 정정한다.
  2) kr-golf-0202 서서울CC — 새 `rental.fee_text` 의 120,000원은 5인승 카트 대여료다.
     공식 요금표의 "골프클럽대여 Full Set 80,000원"(퍼터·드라이버 20,000, 골프화 5,000)으로
     정정하고 `full_set` 80,000 과 맞춘다.
  3) kr-golf-0262 센테리움CC — "브랜드에 따라 브랜드별 …" 중복 문구 정리.
  4) kr-golf-0488 골프존카운티 드래곤 — 다른 골프존카운티 구장과 같은 해요체 문장으로 통일.
  5) kr-golf-0377 부곡CC — 캐디피 140,000원에 출처(카카오골프 공지)를 붙이고 문장을 보완.
  6) kr-golf-0063 유니아일랜드 — 노캐디 값에서 빠진 카트 세팅비 20,000원을 되살린다
     (카카오골프 공지 "1팀당 카트 세팅 비용 2만원 현장결제").
  7) kr-golf-0301 경주신라CC — `master.nearest_ic` 가 '동여주IC'로 잘못 들어가 있었다.
     공식 홈페이지 오시는 길(경부고속도로 경주IC → 보문단지)에 맞춰 고치고, 새로 붙은
     `briefing.course_notes` 문장도 같은 내용으로 맞춘다.
  8) kr-golf-0165·0166 — 공식 요금표 값으로 `rental.official`·`fee.official_rental` 정리.

실행: python3 scripts/fix_supplement_2026_11_29.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NJC_URL = "https://www.naejangsancc.com/guide/golfInfo"
SSEOUL_URL = "http://www.seoseoul.co.kr/html/reservation/reservation_03.asp"
KAKAO_BUGOK = "https://www.kakao.golf/golf/304"
KAKAO_UNI = "https://www.kakao.golf/golf/392"
FEES_88 = "https://88countryclub.co.kr/Guide/Fees.aspx"
NAMBU_URL = "https://www.namboocc.co.kr/reservation/usingCharge.do"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    by = {c["course_id"]: c for c in doc["courses"]}
    changed: list[str] = []

    def touch(cid: str) -> None:
        changed.append(cid)

    # 1) 내장산골프&리조트 — 카트 대여료가 클럽 대여료로 들어가 있던 건
    c = by["kr-golf-0503"]["rental"]
    c["full_set"] = 50000
    c["fee_text"] = "클럽 대여는 1세트 50,000원, 1개 10,000원이에요"
    c["source_url"] = NJC_URL
    ev = "•클럽대여료 - 1set: 50,000원, 1개: 10,000원"
    if ev not in (c.get("evidence") or []):
        c.setdefault("evidence", []).append(ev)
    c["official"] = {"value": 50000, "raw": ev, "label": "클럽대여료",
                     "url": NJC_URL, "source": "공식 요금표"}
    by["kr-golf-0503"]["fee"]["official_rental"] = dict(c["official"])
    touch("kr-golf-0503")

    # 2) 서서울CC — 120,000원은 5인승 카트 대여료
    c = by["kr-golf-0202"]["rental"]
    c["full_set"] = 80000
    c["fee_text"] = "18홀 풀세트 기준 80,000원이에요(퍼터·드라이버 20,000원, 골프화 5,000원은 따로)"
    c["source_url"] = SSEOUL_URL
    c["official"] = {"value": 80000, "raw": "골프클럽대여 Full Set 80,000원 / 퍼터 20,000원 / 드라이버 20,000원 / 골프화 5,000원",
                     "label": "골프클럽대여(Full Set)", "url": SSEOUL_URL, "source": "공식 요금표"}
    by["kr-golf-0202"]["fee"]["official_rental"] = dict(c["official"])
    touch("kr-golf-0202")

    # 3) 센테리움CC — 중복 문구
    by["kr-golf-0262"]["rental"]["fee_text"] = "브랜드에 따라 50,000~80,000원(18홀)이에요"
    touch("kr-golf-0262")

    # 4) 골프존카운티 드래곤 — 해요체 통일
    by["kr-golf-0488"]["rental"]["fee_text"] = "풀세트 50,000원, 퍼터 20,000원이에요"
    touch("kr-golf-0488")

    # 5) 부곡CC — 캐디피 출처
    cad = by["kr-golf-0377"]["fee"]["caddie"]
    cad["value"] = 140000
    cad["text"] = "예약 앱 공지 기준 140,000원/팀이에요(공식 요금표에는 없어요)"
    cad["source_url"] = KAKAO_BUGOK
    cad["source"] = "카카오골프 공지"
    touch("kr-golf-0377")

    # 6) 유니아일랜드 — 노캐디 카트 세팅비
    nc = by["kr-golf-0063"]["ops"]["nocaddie"]
    nc["value"] = "노캐디 티타임을 운영해요. 노캐디로 예약하면 캐디가 배정되지 않고, 1팀당 카트 세팅비 20,000원이 붙어요."
    nc["source_url"] = KAKAO_UNI
    touch("kr-golf-0063")

    # 7) 경주신라CC — 최근접 IC
    m = by["kr-golf-0301"]["master"]
    m["nearest_ic"] = {"name": "경주IC", "distance_km": None,
                       "source": "공식 홈페이지 오시는 길(경부고속도로 경주IC → 보문단지)"}
    by["kr-golf-0301"]["briefing"]["course_notes"] = (
        "경북 경주시에 있는 회원제 36홀 골프장이에요. 경부고속도로 경주IC에서 보문단지로 들어가면 돼요."
    )
    touch("kr-golf-0301")

    # 8) 88골프장·남부CC — 공식 요금표 값으로 정리
    c = by["kr-golf-0165"]["rental"]
    c["source_url"] = FEES_88
    c["official"] = {"value": 30000,
                     "raw": "골프채(SET) 30,000원 / 골프화 5,000원 / 골프채(퍼터) 5,000원",
                     "label": "대여요금", "url": FEES_88, "source": "공식 요금표"}
    by["kr-golf-0165"]["fee"]["official_rental"] = dict(c["official"])
    touch("kr-golf-0165")

    by["kr-golf-0166"]["fee"]["official_rental"] = dict(by["kr-golf-0166"]["rental"]["official"])
    touch("kr-golf-0166")

    # 9) 비전힐스C.C — 화면 문구에 남은 내부 정정 메모를 지우고 공식 "대여채 7만원" 으로 정리
    VH_URL = "https://www.visionhillscc.co.kr/guide/guide02.asp"
    c = by["kr-golf-0114"]["rental"]
    c["available"] = True
    c["full_set"] = 70000
    c["fee_text"] = "18홀 대여채 기준 70,000원이에요"
    c["source_url"] = VH_URL
    c["official"] = {"value": 70000, "raw": "◎ 대여채 : 7만원", "label": "대여채",
                     "url": VH_URL, "source": "공식 요금표"}
    by["kr-golf-0114"]["fee"]["official_rental"] = dict(c["official"])
    touch("kr-golf-0114")

    # 10) 무안CC — 카트 요금이 클럽 대여 문구·공식값으로 붙어 있던 건. 대여 정보가 없으니 비운다
    c = by["kr-golf-0017"]["rental"]
    c["fee_text"] = None
    c["official"] = None
    by["kr-golf-0017"]["fee"]["official_rental"] = None
    touch("kr-golf-0017")

    # 11) 화면에 나가는 값의 구분자 통일 — 목록·타일이 " / " 와 "·" 를 섞어 쓰지 않게
    for course in doc["courses"]:
        cid = course["course_id"]
        touched_course = False
        for sec in ("ops", "facilities"):
            for key, field in (course.get(sec) or {}).items():
                if isinstance(field, dict) and isinstance(field.get("value"), str):
                    v = field["value"]
                    if " / " in v:
                        nv = v.replace(" / ", " · ")
                        if nv == "풀세트 50,000원 · 퍼터 20,000원":
                            nv = "풀세트 50,000원, 퍼터 20,000원이에요"
                        field["value"] = nv
                        touched_course = True
        rt = course.get("rental") or {}
        for key in ("fee_text", "brand", "nine_hole", "reservation", "range_finder", "available"):
            v = rt.get(key)
            if isinstance(v, str) and " / " in v:
                nv = v.replace(" / ", " · ")
                if nv == "풀세트 50,000원 · 퍼터 20,000원":
                    nv = "풀세트 50,000원, 퍼터 20,000원이에요"
                if nv == "18홀 50,000원 · 골프채 대여료를 안내해요":
                    nv = "18홀 기준 50,000원이에요"
                rt[key] = nv
                touched_course = True
        if touched_course:
            changed.append(cid)

    print(f"교정 {len(set(changed))}곳: {', '.join(sorted(set(changed)))}")
    if not args.apply:
        print("(미리보기 — --apply 로 실제 반영)")
        return 0
    with open(SOURCE, "w", encoding="utf-8") as fp:
        json.dump(doc, fp, ensure_ascii=False, indent=1)
        fp.write("\n")
    print("저장:", os.path.relpath(SOURCE, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
