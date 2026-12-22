#!/usr/bin/env python3
"""2026-12-23 일일 패치 후처리 — 1차 출처 대조에서 확인된 값·문구 정정.

  1) kr-golf-0448 스프링베일리조트 — 주중 관측최저가 75,000 → 70,000
        인원(k432) 공개 티타임 API에서 2027.01.04·01.05 양일 9홀×2(18홀)
        티타임이 티스캐너 21개·네이버 21개씩 70,000원(3~4인, 최대 4인)으로
        확인된다. 12/28~31 75,000원과 같은 상품 구조이므로 14일 관측 창의
        주중 최저는 70,000원이다(0504·0485와 같은 기준). 주말 60,000원은
        12/26·27 9홀×2 티스캐너·카카오·네이버 실측과 일치.

  2) kr-golf-0137 한림안성 — 주말 관측최저가 35,000 → 60,000
        패치(05:30 수집)는 12/26 40,000원·12/27 35,000원 골프몬 양도 매물을
        잡았으나, 07:38 기준 골프덕(날짜별 최저가·지금 살 수 있는 매물)에서
        두 매물이 사라졌다. 현재 12/26은 65,000원(골프몬 09:56), 12/27은
        60,000원(골팡 09:49)이 가장 싼 9홀 양도 매물이고, 12/23 35,000원
        (골프몬 09:00)은 그대로 남아 있다.

    python3 scripts/polish_daily_patch_2026_12_23.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

NOTE_0448 = {
    "ko": ("9홀 코스를 두 번 도는 9홀×2(18홀) 4인 티타임 가운데 가장 싼 1인 그린피예요. 9홀 한 번 요금과는 달라요. "
           "주중 값은 2027.01.04~2027.01.05 9홀×2 티타임이 70,000원으로 지난 값(75,000원)보다 5,000원 내려갔어요. "
           "2026.12.28~2026.12.31에는 75,000원이에요. "
           "주말 값은 2026.12.26~2026.12.27 9홀×2 티타임이 60,000원으로 지난 값(85,000원)보다 25,000원 내려갔어요. "
           "2027.01.02~2027.01.03에는 90,000원이에요."),
    "en": ("The lowest per-person green fee among 4-player tee times for 9 holes × 2 (18 holes), playing the nine-hole course twice. "
           "It differs from the price for a single nine-hole round. "
           "The weekday rate dropped to KRW 70,000 on 2027.01.04–2027.01.05, KRW 5,000 below the previous KRW 75,000; "
           "it is KRW 75,000 on 2026.12.28–2026.12.31. "
           "The weekend rate dropped to KRW 60,000 on 2026.12.26–2026.12.27, KRW 25,000 below the previous KRW 85,000, "
           "and is KRW 90,000 on 2027.01.02–2027.01.03."),
    "jp": ("9ホールを2回まわって18ホールを回る9ホール×2（18ホール）の4人ティータイムのうち、最も安い1人グリーンフィーです。"
           "9ホール1回の料金とは異なります。"
           "平日料金は2027.01.04〜2027.01.05に70,000ウォンへ下がり、以前の75,000ウォンより5,000ウォン安くなりました。"
           "2026.12.28〜2026.12.31は75,000ウォンです。"
           "週末料金は2026.12.26〜2026.12.27に60,000ウォンへ下がり、以前の85,000ウォンより25,000ウォン安くなりました。"
           "2027.01.02〜2027.01.03は90,000ウォンです。"),
}

NOTE_0137 = {
    "ko": ("골프덕에 올라온 9홀 양도 티 가운데 가장 싼 1인 그린피예요. "
           "2026.12.23 평일 35,000원, 2026.12.26 토요일 65,000원, 2026.12.27 일요일 60,000원이에요. "
           "같은 기간 티업엔조이 9홀×2(18홀) 4인은 60,000원부터, 티픽 조인은 9홀 60,000원부터라 9홀 단품 양도 매물 기준을 유지해요."),
    "en": ("The lowest per-person green fee among nine-hole resale listings posted on Golfduck. "
           "It is 35,000 won on weekday 2026.12.23, 65,000 won on Saturday 2026.12.26, and 60,000 won on Sunday 2026.12.27. "
           "TeeUpNJoy's four-player 9 holes × 2 (18 holes) starts at 60,000 won and Teepick join listings start at 60,000 won "
           "for nine holes, so the single nine-hole resale listing basis is retained."),
    "jp": ("ゴルフダックに掲載された9ホール譲渡ティーのうち最も安い1人グリーンフィーです。"
           "2026.12.23の平日35,000ウォン、2026.12.26土曜65,000ウォン、2026.12.27日曜60,000ウォンです。"
           "同じ期間、ティーアップエンジョイの9ホール×2（18ホール）4人は60,000ウォンから、ティーピックのジョインは9ホール60,000ウォンからですので、"
           "9ホール単品の譲渡物件基準を維持します。"),
}


def lang_fee(c: dict, lang: str | None) -> dict:
    if lang is None:
        return c.setdefault("fee", {})
    return c.setdefault("i18n", {}).setdefault(lang, {}).setdefault("fee", {})


def apply(doc: dict, apply_changes: bool) -> list[str]:
    courses = {c["course_id"]: c for c in doc["courses"]}
    log: list[str] = []

    # 1) 0448 주중 75,000 → 70,000 + note KO/EN/JP
    m = courses["kr-golf-0448"]["fee"]["market"]
    if m.get("weekday_min") != 70000:
        log.append(f"0448 weekday {m.get('weekday_min')} → 70000")
        m["weekday_min"] = 70000
    # 2) 0137 주말 35,000 → 60,000
    m = courses["kr-golf-0137"]["fee"]["market"]
    if m.get("weekend_min") != 60000:
        log.append(f"0137 weekend {m.get('weekend_min')} → 60000")
        m["weekend_min"] = 60000

    for cid, note in (("kr-golf-0448", NOTE_0448), ("kr-golf-0137", NOTE_0137)):
        c = courses[cid]
        for lang in (None, "en", "jp"):
            key = lang or "ko"
            mk = lang_fee(c, lang).setdefault("market", {})
            if mk.get("note") != note[key]:
                mk["note"] = note[key]
                log.append(f"{cid[-4:]} note({key})")

    if apply_changes:
        with open(SOURCE, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write("\n")
    return log


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    with open(SOURCE, encoding="utf-8") as f:
        doc = json.load(f)
    log = apply(doc, args.apply)
    for line in log:
        print(line)
    print(f"{len(log)}건 " + ("저장 완료" if args.apply else "미리보기 — --apply 로 반영"))


if __name__ == "__main__":
    main()
