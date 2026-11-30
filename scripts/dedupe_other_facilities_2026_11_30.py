#!/usr/bin/env python3
"""`facilities.other`(기타 시설)에서 전용 필드와 겹치는 시설 이름을 걷어 낸다 (2026-11-30).

전용 필드(`proshop`·`practice`·`indoor_range`·`lodging`·`locker_sauna`·`food`)에 이미 값이 있는
구장에서, `other` 에 같은 시설이 다시 적혀 있으면 그 이름만 지운다. 남는 시설(`편의점`·`카페·라운지`·
`스크린골프`·`VIP 락카룸` 등)은 그대로 두고, 모두 걷어 내 `other` 가 비면 `null` 로 만든다.

원칙
  - 전용 필드에 **값이 있을 때만** 그 이름을 지운다(값이 없으면 `other` 가 유일한 근거다).
  - 낱말을 통째로 맞춰 지운다. `경식당` 의 `식당`, `실외 골프연습장` 의 `골프연습장`, `VIP 락카룸` 의
    `락카룸` 처럼 다른 시설을 이루는 낱말은 건드리지 않는다(`GUARD_PREFIX`).
  - 사우나·스파·찜질은 `locker_sauna` 값에 그 낱말이 있을 때만 지운다.
  - 문장으로 쓴 값(`…가 있어요`)은 그 문장의 시설이 **전부** 중복일 때만 비운다. 일부만 중복인 문장은
    문장을 다시 쓰지 않고 그대로 두고 보고한다(뜻이 바뀌는 것을 막는다).
  - `i18n.en`/`i18n.jp` 의 같은 자리도 함께 맞춘다 — 값이 비면 항목을 지우고, 남는 목록은 이름별
    역어로 다시 적는다. 역어가 없는 이름이 남으면 그 구장은 손대지 않고 보고한다.

사용:
    python3 scripts/dedupe_other_facilities_2026_11_30.py --dry-run   # 바뀔 내용만 출력
    python3 scripts/dedupe_other_facilities_2026_11_30.py             # 적용
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

# 낱말 경계 — 값 안에서 시설 이름을 나누는 글자
SPLIT_RE = re.compile(r"\s*[·,/]\s*|\s*(?:와|과|및|그리고)\s+")

# 문장인지 판별 — 서술어가 붙어 있으면 문장으로 본다
SENTENCE_RE = re.compile(r"(있어요|있습니다|없어요|운영해요|운영합니다|이용할 수 있어요|있고|합니다|해요)\s*\.?\s*$")
# 이름 뒤에 붙는 서술어·조사
TAIL_RE = re.compile(r"\s*(?:이|가|을|를|은|는|도)?\s*(?:있어요|있습니다|없어요|운영해요|운영합니다|"
                     r"이용할 수 있어요|같이 있어요|함께 있어요|시설이 있어요|시설이 있고)?\s*\.?\s*$")

# 전용 필드별 이름 — 이 이름이 `other` 에 또 적혀 있으면 지운다
NAMES = {
    "proshop": ["프로샵", "프로페셔널샵", "골프샵"],
    "practice": ["퍼팅 연습 그린", "드라이빙 레인지", "어프로치 연습", "벙커 연습장", "벙커 연습",
                 "숏게임 연습장", "골프연습장"],
    "indoor_range": ["실내 연습장", "실내 타석"],
    "lodging": ["숙박", "골프텔", "콘도"],
    "locker_sauna": ["사우나", "락커룸", "락카룸", "락커", "락카", "스파", "찜질"],
    "food": ["레스토랑", "식당", "다이닝", "카페", "라운지"],
    "snack_bar": ["그늘집", "스낵바"],
    "shuttle": ["셔틀버스", "셔틀"],
    "ev_charge": ["전기차 충전기", "전기차 충전"],
    "night": ["야간 라운드"],
}
# 값에 그 낱말이 있어야만 지우는 필드
NEEDS_SELF = {"locker_sauna", "food", "ev_charge"}
# 앞에 이 말이 붙어 있으면 다른 시설이다
GUARD_PREFIX = ("VIP ", "VIP", "프라이빗 ", "전용 ", "실외 ", "실내 ", "야외 ")

# 남는 이름의 역어 — (영어, 일본어). 없으면 그 구장은 손대지 않는다.
NAME_I18N = {
    "프로샵": ("Pro shop", "プロショップ"),
    "골프샵": ("Golf shop", "ゴルフショップ"),
    "편의점": ("Convenience store", "コンビニ"),
    "카페": ("Café", "カフェ"),
    "라운지": ("Lounge", "ラウンジ"),
    "수영장": ("Pool", "プール"),
    "스파": ("Spa", "スパ"),
    "찜질": ("Jjimjil spa", "チムジルバン"),
    "피트니스": ("Fitness centre", "フィットネス"),
    "피트니스클럽": ("Fitness club", "フィットネスクラブ"),
    "스타트하우스": ("Start house", "スタートハウス"),
    "클럽하우스": ("Clubhouse", "クラブハウス"),
    "골프센터": ("Golf centre", "ゴルフセンター"),
    "연회장": ("Banquet hall", "宴会場"),
    "커피숍": ("Coffee shop", "コーヒーショップ"),
    "세미나실": ("Seminar room", "セミナールーム"),
    "PDR": ("PDR", "PDR"),
    "VIP 락카룸": ("VIP locker room", "VIPロッカー室"),
    "락카룸": ("Locker room", "ロッカー室"),
    "골프백 보관": ("Golf bag storage", "ゴルフバッグ保管"),
    "발렛 파킹": ("Valet parking", "バレットパーキング"),
    "주차": ("Parking", "駐車場"),
}
# 이름에 덧붙은 괄호 설명은 역어를 만들 때 같은 모양으로 옮긴다
PAREN_NOTE = {"(064-798-7156)": ("(064-798-7156)", "（064-798-7156）")}


def has_value(field):
    return isinstance(field, dict) and field.get("value") not in (None, "", [])


def split_names(value):
    """값을 시설 이름 목록으로 — 괄호 안은 쪼개지 않는다."""
    parts, depth, buf, i = [], 0, "", 0
    while i < len(value):
        ch = value[i]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if depth == 0:
            m = SPLIT_RE.match(value, i)
            if m:
                parts.append(buf)
                buf = ""
                i = m.end()
                continue
        buf += ch
        i += 1
    parts.append(buf)
    return [p.strip() for p in parts if p.strip()]


def bare(name):
    """이름에서 서술어·조사를 떼고 비교용 낱말만 남긴다."""
    s = TAIL_RE.sub("", name).strip(" .,")
    return s


def dup_field(name, facilities):
    """이 이름이 이미 값이 있는 전용 필드의 시설이면 그 필드 이름을 돌려준다."""
    for prefix in GUARD_PREFIX:
        if name.startswith(prefix):
            return None
    for field, names in NAMES.items():
        for n in names:
            if name != n:
                continue
            if not has_value(facilities.get(field)):
                continue
            if field in NEEDS_SELF:
                fval = str(facilities[field].get("value") or "")
                if n not in fval:
                    continue
            return field
    return None


def plan(value, facilities):
    """(지울 이름들, 남는 이름들, 문장인가) — 지울 이름이 없으면 빈 목록."""
    names = split_names(value)
    sentence = bool(SENTENCE_RE.search(value))
    drops, keeps = [], []
    for raw in names:
        name = bare(raw)
        if dup_field(name, facilities):
            drops.append(raw)
        else:
            keeps.append(raw)
    return drops, keeps, sentence


def i18n_value(keeps):
    """남는 이름을 EN/JP 로 — 모르는 이름이 있으면 None."""
    en, jp = [], []
    for raw in keeps:
        name = bare(raw)
        note = ""
        if "(" in name:
            head, _, rest = name.partition("(")
            note = "(" + rest
            name = head.strip()
        hit = NAME_I18N.get(name)
        if not hit:
            return None
        en.append(hit[0] + ((" " + note) if note else ""))
        jp.append(hit[1] + ((" " + PAREN_NOTE.get(note, ("", ""))[1]) if note else ""))
    return ", ".join(en), "・".join(jp)


def main(argv):
    dry = "--dry-run" in argv
    data = json.load(open(SRC, encoding="utf-8"))
    emptied, trimmed, skipped = [], [], []
    for course in data["courses"]:
        fac = course.get("facilities") or {}
        other = fac.get("other")
        if not has_value(other):
            continue
        before = str(other.get("value")).strip()
        drops, keeps, sentence = plan(before, fac)
        if not drops:
            continue
        cid, name = course["course_id"], (course.get("master") or {}).get("name")
        if not keeps:
            emptied.append((cid, name, before))
            if not dry:
                fac["other"] = {"value": None, "evidence": []}
                for lang in ("en", "jp"):
                    f = ((course.get("i18n") or {}).get(lang) or {}).get("facilities") or {}
                    f.pop("other", None)
            continue
        if sentence:
            # 일부만 중복인 문장은 문장을 다시 쓰지 않는다
            skipped.append((cid, name, before, keeps))
            continue
        pair = i18n_value(keeps)
        if pair is None:
            skipped.append((cid, name, before, keeps))
            continue
        after = " · ".join(k.strip() for k in keeps)
        trimmed.append((cid, name, before, after, pair))
        if not dry:
            other["value"] = after
            other["value_from"] = "dedupe_2026_11_30"
            for lang in ("en", "jp"):
                f = ((course.get("i18n") or {}).get(lang) or {}).get("facilities") or {}
                if "other" in f:
                    f["other"] = {"value": pair[0] if lang == "en" else pair[1]}
    print(f"{'[dry-run] ' if dry else ''}기타 시설 중복 정리 — 비움 {len(emptied)} · 목록 정리 {len(trimmed)} "
          f"· 그대로 둠 {len(skipped)}")
    for cid, name, before in emptied:
        print(f"  = {cid} {name}: '{before}' → null")
    for cid, name, before, after, pair in trimmed:
        print(f"  ~ {cid} {name}: '{before}' → '{after}' | EN '{pair[0]}' | JP '{pair[1]}'")
    for cid, name, before, keeps in skipped:
        print(f"  ! {cid} {name}: '{before}' — 남는 이름 {keeps} (문장/역어 없음, 그대로 둠)")
    if not dry:
        with open(SRC, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("적용 완료 —", SRC)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
