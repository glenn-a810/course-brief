#!/usr/bin/env python3
"""그린피 기준 홀수(`fee.holes`) 기록 — 9·12·6홀 등 18홀 미만 구장 전수 점검 (2026-12-01).

배경
  상세 화면의 그린피 히어로·요금 카드·계산기가 "1인 · 18홀 · 비회원"을 고정 문구로 써서,
  9홀·12홀 기준으로 매긴 요금도 18홀 요금처럼 보였다(예: 포천아도니스 대중골프장 45,000원).

규칙
  - `fee.holes` = 그린피 금액이 매겨진 **라운드 홀수**.
  - 표준 라운드(18홀) 기준이면 필드를 **넣지 않는다**(없으면 18홀 — 27·36·45홀 구장의 1라운드 포함).
  - 9홀 단일 라운드 기준이면 9, 6홀·8홀·12홀 전용 라운드 기준이면 그 홀수.
  - 요금표에 홀수 기준이 적혀 있지 않아 **확인하지 못한 구장은 `null`** — 화면은 홀수를 쓰지 않는다.
    (9홀 구장이라고 해서 9홀 기준이라 단정하지 않는다. 18홀(9홀 2회) 기준으로 게시한 곳이 더 많다.)
  - 18홀 미만 307곳을 전수 확인했다: 공식 요금표·요금 문구(`basis`·`note`·`official_green`·
    `official_detail`)를 먼저 읽고, 문구에 홀수가 없으면 공식 요금표 게시값을 대조했다
    (2026-12-01 확인. 예: 링크나인 18홀 130,000 / 9홀 65,000 — 저장값 130,000 은 18홀).

사용
  python3 scripts/apply_fee_holes_2026_12_01.py --dry-run   # 판정표만 출력
  python3 scripts/apply_fee_holes_2026_12_01.py             # 원본 JSON 에 기록
  → 이어서 `npm run data:build` 로 data/v29 를 다시 만든다.
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# 9홀 1회 기준 — 요금표·요금 문구가 9홀 기준임을 밝힌 구장
NINE = {
    "kr-golf-0005": "옥과기안CC — 요금표 9홀 1회(카트 포함) 50,000·65,000 / 18홀 셀프 90,000·120,000",
    "kr-golf-0034": "백양우리CC — 요금표 9홀 1회 50,000·65,000 / 18홀(카트 포함) 100,000·130,000",
    "kr-golf-0062": "강화웰빙CC — 요금표가 9홀 전용 기준",
    "kr-golf-0076": "대덕복지센터 — 9홀 1회 기준, 18홀은 2회전",
    "kr-golf-0168": "코리아대중CC — 9홀 1회 기준 요금",
    "kr-golf-0182": "지산퍼블릭 — 9홀 1회 기준 요금",
    "kr-golf-0218": "포천아도니스 대중골프장 — 9홀 1인 요금(18홀은 전·후반 합산)",
    "kr-golf-0243": "에콜리안제천 — 9홀 기준 40,000·50,000(18홀은 75,000·95,000)",
    "kr-golf-0254": "골드나인cc — 9홀 기준 40,000·60,000(18홀은 80,000·120,000)",
    "kr-golf-0270": "계룡산골프장 — 9홀 카트비 포함 1인 요금",
    "kr-golf-0299": "가든골프클럽 — 9홀 비회원 주중 2부 49,000",
    "kr-golf-0305": "마우나오션블루 — 주중 9홀 92,500 / 주말 9홀 105,000",
    "kr-golf-0316": "유니밸리C.C — 9홀 1인 기준(18홀 60,000~65,000은 별도)",
    "kr-golf-0424": "영랑호컨트리클럽 — 1인·9홀 일반요금",
    "kr-golf-0437": "인터불고원주골프클럽 — 2026-11 실거래 9홀 40,000~/18홀 80,000~",
    "kr-golf-0448": "스프링베일리조트 — 9홀 50,000~60,000 / 18홀 90,000~130,000",
    "kr-golf-0459": "용평리조트대중골프장 — 1인·9홀 1회 60,000·80,000",
    "kr-golf-0545": "광주 체력단련장 — 민간인 사례요금(9홀) 58,000",
}

# 18홀 미만이지만 전용 라운드 홀수가 따로 있는 구장
OTHER = {
    "kr-golf-0008": (12, "광양CC — 6홀 코스를 두 번 도는 12홀 기준(카트 포함)"),
    "kr-golf-0095": (6, "1·2·3 골프장 — 6홀 전용 구장, 6홀 1인 요금"),
    "kr-golf-0462": (6, "휘닉스대중골프장 — 6홀 1인 요금(18홀 환산 아님)"),
    "kr-golf-0069": (8, "송도골프클럽 — 8홀 1회 50,000·60,000(16홀 2회 100,000·120,000)"),
}

# 요금표·공개 자료에 홀수 기준이 없어 확인하지 못한 구장 — 화면에 홀수를 쓰지 않는다
UNKNOWN = {
    "kr-golf-0004": "르오네뜨CC — 공식 요금표에 홀수 표기 없음(9홀 구장)",
    "kr-golf-0010": "나주CC — 요금표에 홀수 표기 없음, 자료 간 기준이 엇갈림",
    "kr-golf-0022": "순천CC — 요금표에 홀수 표기 없음",
    "kr-golf-0098": "올림픽 골프장 — 2026년 11월 공지에 홀수 표기 없음",
    "kr-golf-0120": "아세코밸리골프클럽 — 관측 최저가만 있고 공식 요금표 없음",
    "kr-golf-0149": "빅토리아일반대중골프장 — 관측 최저가만 있고 공식 요금표 없음",
    "kr-golf-0174": "석천CC — 요금표에 9홀/18홀 기준 구분 없음",
    "kr-golf-0179": "용인CC — 요금표에 9홀/18홀 기준 구분 없음",
    "kr-golf-0190": "더반 골프클럽 — 요금표에 홀수 표기 없음",
    "kr-golf-0225": "라비돌컨트리클럽 — 관측 최저가만 있고 공식 요금표 없음",
    "kr-golf-0314": "대가야CC — 요금표에 홀수 표기 없음(그린피는 월별 공지)",
    "kr-golf-0320": "애플밸리C.C — 요금표에 홀수 표기 없음",
    "kr-golf-0344": "청하이스턴C.C — 요금표에 '9홀/18홀' 구분이 없어 기준 미확인",
    "kr-golf-0429": "동서울레스피아 — 고지가에 홀수 표기 없음",
}

# 27홀 이상 구장·18홀 구장은 1라운드(18홀) 기준 — 필드를 넣지 않는다(기본값).
# 9홀 구장이어도 요금을 18홀(9홀 2회) 기준으로 게시한 곳은 같은 이유로 필드가 없다.
EIGHTEEN_EXAMPLES = {
    "kr-golf-0041": "오시아노골프클럽 — '오시아노 9홀 2회' 188,000·247,000 (18홀)",
    "kr-golf-0047": "하이스트컨트리클럽 — 1인 18홀(9홀 2회)",
    "kr-golf-0201": "베스트밸리 — 18홀(9홀 2회) 170,000·210,000",
    "kr-golf-0227": "링크나인골프클럽 — 요금표 18홀 130,000 / 9홀 65,000, 저장값은 18홀",
    "kr-golf-0230": "화성골프클럽 — 18홀(9홀 2회) 130,000·170,000",
    "kr-golf-0156": "여주썬밸리 — 요금표에 '18홀 기준' 명시",
    "kr-golf-0495": "케이밸리컨트리클럽 — 18홀(9홀 2회) 105,000·130,000",
    "kr-golf-0308": "선리치G.C — 18홀(9홀 2회) 기준 55,000~",
    "kr-golf-0130": "안성베네스트 일반대중홀 — 저장값 230,000·290,000은 18홀 비회원가(9홀 동코스 요금은 별도)",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--src", default=SRC)
    args = ap.parse_args()

    with open(args.src, encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    counts = {"18 (기본)": 0, "9": 0, "기타": 0, "미확인": 0}
    changed = 0
    for course in data["courses"]:
        cid = course["course_id"]
        master = course.get("master") or {}
        holes = (master.get("holes") or {}).get("total")
        fee = course.get("fee")
        if not isinstance(fee, dict):
            continue
        if holes == 18 and cid not in NINE and cid not in OTHER and cid not in UNKNOWN:
            counts["18 (기본)"] += 1
            continue
        if cid in NINE:
            value, why = 9, NINE[cid]
            counts["9"] += 1
        elif cid in OTHER:
            value, why = OTHER[cid][0], OTHER[cid][1]
            counts["기타"] += 1
        elif cid in UNKNOWN:
            value, why = None, UNKNOWN[cid]
            counts["미확인"] += 1
        else:
            counts["18 (기본)"] += 1
            rows.append((cid, master.get("name"), holes, 18, "18홀 기준(18홀 구장 또는 표준 라운드)"))
            fee.pop("holes", None)
            continue
        rows.append((cid, master.get("name"), holes, value, why))
        if fee.get("holes", "<없음>") != value:
            changed += 1
        fee["holes"] = value

    # 점검: 18홀 구장인데 9·기타로 판정된 곳은 없어야 한다
    bad = [r for r in rows if (r[2] or 0) >= 18 and r[3] not in (18, None)]
    if bad:
        print("!! 18홀 이상 구장에 18홀 미만 기준이 붙었습니다:", bad)
        return 1

    print(f"판정 {len(rows)}곳 · 변경 {changed}곳")
    print("  " + " · ".join(f"{k} {v}곳" for k, v in counts.items()))
    only = [r for r in rows if r[2] != 18]
    print(f" 18홀 미만 구장 {len(only)}곳 중 9홀 기준 {counts['9']} · 기타 {counts['기타']} · 미확인 {counts['미확인']} · 18홀 기준 {len(only) - counts['9'] - counts['기타'] - counts['미확인']}")
    if args.dry_run:
        for cid, name, holes, value, why in rows:
            if value != 18:
                print(f"  {cid}  {name}  ({holes}홀)  → {value if value is not None else '미확인'}   {why}")
        return 0

    with open(args.src, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"기록 완료 → {os.path.relpath(args.src, ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
