#!/usr/bin/env python3
"""도로명·지번주소 병행 제공 + 회원제·대중제 혼재 구장 구분 반영 (2026-11-30).

원본 `data/source/golf_courses_all_v29.json` 의 master 에 다음을 더한다.

  address_road      도로명주소 (없으면 null — 사업 예정지·산지 필지)
  address_lot       지번주소
  address_source    두 값의 출처
  address_flag      `road_unassigned`(도로명 미부여) · `lot_area_only`(지번이 '일원' 표기)
  membership_sections  한 시설에 회원제·대중제(·비회원제)가 함께 있을 때 구분별 목록

i18n.en/jp 의 master 에도 `address_road`·`address_lot` 로마자 표기를 넣는다
(`scripts/romanize_ko.py`).

사용:
    python3 scripts/apply_dual_address_2026_11_30.py            # 적용
    python3 scripts/apply_dual_address_2026_11_30.py --check    # 적용 결과만 확인
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from romanize_ko import romanize_address  # noqa: E402

SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
ADDR = os.path.join(ROOT, "data", "source", "dual_address_2026_11_30.json")
SECT = os.path.join(ROOT, "data", "source", "membership_sections_2026_11_30.json")


def _is_road(addr):
    """도로명주소인지(…로·길 + 번지). 확인 표에만 쓰는 도우미."""
    import re
    return bool(addr) and bool(re.search(r"(로|길)\s*\d", addr))


def apply(check: bool = False) -> int:
    data = json.load(open(SRC, encoding="utf-8"))
    addr = json.load(open(ADDR, encoding="utf-8"))
    sect = json.load(open(SECT, encoding="utf-8"))
    missing = 0
    for course in data["courses"]:
        cid = course["course_id"]
        a = addr.get(cid)
        m = course.setdefault("master", {})
        if not a:
            missing += 1
            continue
        m["address_road"] = a["address_road"]
        m["address_lot"] = a["address_lot"]
        if a.get("flag"):
            m["address_flag"] = a["flag"]
        else:
            m.pop("address_flag", None)
        sections = sect.get(cid)
        if sections:
            m["mixed_membership"] = True
            m["membership_sections"] = sections
        else:
            m.pop("mixed_membership", None)
            m.pop("membership_sections", None)
        i18n = course.setdefault("i18n", {})
        for lang in ("en", "jp"):
            tree = i18n.setdefault(lang, {})
            master = tree.setdefault("master", {})
            master["address_road"] = romanize_address(a["address_road"] or "")
            master["address_lot"] = romanize_address(a["address_lot"] or "")
            if sections:
                # 구분별 주소도 같은 자리끼리 덮어쓴다(`web/assets/localize.ts` 배열 규칙)
                master["membership_sections"] = [
                    {
                        "address_road": romanize_address(s.get("address_road") or ""),
                        "address_lot": romanize_address(s.get("address_lot") or ""),
                    }
                    for s in sections
                ]
            else:
                master.pop("membership_sections", None)
    if check:
        n = sum(1 for c in data["courses"] if (c.get("master") or {}).get("address_road"))
        l = sum(1 for c in data["courses"] if (c.get("master") or {}).get("address_lot"))
        s = sum(1 for c in data["courses"] if (c.get("master") or {}).get("membership_sections"))
        print(f"도로명 {n} · 지번 {l} · 혼재 구장 {s} · 미적용 {missing}")
        return 0
    with open(SRC, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n = sum(1 for c in data["courses"] if c["master"].get("address_road"))
    l = sum(1 for c in data["courses"] if c["master"].get("address_lot"))
    s = sum(1 for c in data["courses"] if c["master"].get("membership_sections"))
    print(f"적용 완료 — 도로명 {n} · 지번 {l} · 혼재 구장 {s} · 미적용 {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(apply("--check" in sys.argv))
