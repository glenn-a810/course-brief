#!/usr/bin/env python3
"""2026-12-04 일일 패치 검수 후처리.

병합 뒤 전수 점검에서 확인한 문제만 고친다. 여러 번 실행해도 같은 결과가 되도록
현재 값을 확인하고 바꾼다.

1) 알림 카드와 '공지 요약'(recent_notice_text)이 같은 휴장 사실을 두 번 말하는 구장
   — 레이크우드(kr-golf-0138)·아시아나(kr-golf-0177) 요약 블록 제거(KO/EN/JP).
2) 최근 공지 요약에 붙은 게시일 메타 `(2026-11-27)`·`(notice of …)`·`（…のお知らせ）`
   제거 — 사용자에게는 게시일을 보여 주지 않는다.
3) 가시 문구의 ISO 날짜(`YYYY-MM-DD`)를 사이트 표기(`YYYY.MM.DD`)로 통일.
4) 공개 예약 채널명(카카오골프·티스캐너·티업엔조이·오늘골프)이 가시 문구에 남은 곳 정리.
5) 내부 조사 메모('전달받은 자료', '확인값', '스냅샷으로 반영')·상대시간('오늘부터')이
   가시 문구에 남은 곳 정리(골프존카운티 진천·솔라고·세레니티강촌·델피노·예미지·보령베이스 등).

실행: python3 scripts/polish_daily_patch_2026_12_04.py [--apply]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from normalize_tone import is_visible  # noqa: E402

SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")

ISO = re.compile(r"(?<!\d)((?:19|20)\d{2})-(\d{2})-(\d{2})(?!\d)")

# 최근 공지 요약의 게시일 메타 — 날짜 하나만 든 괄호는 게시일이다(점 표기 포함)
_D = r"(?:19|20)\d{2}[-.]\d{2}[-.]\d{2}"
META_PAREN = [
    re.compile(rf"\s*\(notice of {_D}\)"),
    re.compile(rf"\s*（{_D}のお知らせ）"),
    re.compile(rf"\s*\({_D}\)"),
    re.compile(rf"\s*（{_D}）"),
    # 공지 한 건에 게시일이 두 개 붙는 경우
    re.compile(rf"\s*\((?:[^()]{{0,20}}?{_D}[^()]{{0,10}}?{_D}[^()]{{0,10}}?)\)"),
    re.compile(rf"\s*（(?:[^（）]{{0,20}}?{_D}[^（）]{{0,10}}?{_D}[^（）]{{0,10}}?)）"),
]


def dot_dates(text: str) -> str:
    return ISO.sub(r"\1.\2.\3", text)


def strip_meta_paren(text: str) -> str:
    for pat in META_PAREN:
        text = pat.sub("", text)
    return text


def get_node(course: dict, lang: str) -> dict:
    return course if lang == "ko" else course.setdefault("i18n", {}).setdefault(lang, {})


# 구장별 수동 교정 — (경로, 언어) → 새 값. None 은 블록 제거.
MANUAL: dict[str, dict[tuple[str, str], object]] = {
    # 알림이 이미 휴장 기간·재개장일을 말한다 — 요약 블록 제거
    "kr-golf-0138": {
        ("briefing.recent_notice_text", "ko"): None,
        ("briefing.recent_notice_text", "en"): None,
        ("briefing.recent_notice_text", "jp"): None,
    },
    "kr-golf-0177": {
        ("briefing.recent_notice_text", "ko"): None,
        ("briefing.recent_notice_text", "en"): None,
        ("briefing.recent_notice_text", "jp"): None,
    },
    # 내부 조사 메모('확인값', '스냅샷으로 반영') → 사용자 문장
    "kr-golf-0246": {
        ("fee.note", "ko"): "공개 요금 정보 기준으로 주중 181,000원·주말 231,000원이에요",
        ("fee.note", "en"): "Public rate information shows KRW 181,000 on weekdays and KRW 231,000 at weekends.",
        ("fee.note", "jp"): "公開料金情報では平日181,000ウォン・週末231,000ウォンです",
    },
    # '전달받은 자료' 같은 출처 메타 제거
    "kr-golf-0294": {
        ("fee.note", "ko"): "공식 요금표 기준으로 199,000/259,000원이에요. 공식 홈페이지는 회원 로그인 후 요금표를 열람하는 구조라 홈페이지에서는 확인하지 못했어요.",
        ("fee.note", "en"): "KRW 199,000/259,000 per the official fee table. The official website opens the fee table only after member login, so it could not be verified there.",
        ("fee.note", "jp"): "公式料金表基準で199,000/259,000ウォンです。公式ホームページは会員ログイン後に料金表を閲覧する構成のため、ホームページでは確認できませんでした",
    },
    "kr-golf-0295": {
        ("fee.note", "ko"): "솔라고 단지 공통 요금표 기준 199,000/259,000원이에요.",
        ("fee.note", "en"): "KRW 199,000/259,000 per the common Solago complex fee table.",
        ("fee.note", "jp"): "ソラゴ団地共通料金表基準で199,000/259,000ウォンです。",
    },
    # 요금표 발행일 메타 제거 + 기계 번역 오류('極性手記') 정정
    "kr-golf-0452": {
        ("fee.note", "ko"): "공식 요금표 기준이에요. 악천후(시간당 3mm 이상 1시간 지속 등)에는 홀별로 정산하고, 시설이용료 10,000원을 뺀 뒤 정산해요.",
        ("fee.note", "en"): "Based on the official rate table. Bad weather (more than 3mm per hour lasting 1 hour, etc.) is settled per hole, excluding the facility usage fee of KRW 10,000.",
        ("fee.note", "jp"): "公式料金表基準です。悪天候（1時間あたり3mm以上が1時間持続など）はホール別に精算し、施設利用料10,000ウォンを除いて精算します。",
    },
    "kr-golf-0419": {
        ("fee.note", "ko"): "12월 운영안내 기준 최고가 250,000원. '최대 27만원'은 극성수기(7·8월) 토·일·공휴일 요금이에요. 전 타임 최소 3인이고, 5일 전까지 예약이 5팀 미만이면 휴장해요. 12월 14일부터는 동계 운영으로 바뀌어요. 12/14~2/5·2/10~12·2/15~18은 단부제(09:50~12:22)로 일반 100,000원(월~금)·120,000원(토·일·공휴일)이고, 2/6~9·2/13~14·2/19~26은 1·2부제로 110,000원(월~금)·130,000원(토·일·공휴일)이에요. 리조트 회원은 20,000원씩 낮아요.",
        ("fee.note", "en"): "The highest price in the December operating guide is KRW 250,000. 'Up to KRW 270,000' applies on Saturdays, Sundays and public holidays in peak season (July and August). At least three players are required at all times, and the course closes if fewer than five teams book five days ahead. Winter operation starts on 14 December. Dec 14–Feb 5, Feb 10–12 and Feb 15–18 use a single block (09:50–12:22) at KRW 100,000 Mon–Fri and KRW 120,000 Sat/Sun/holidays; Feb 6–9, Feb 13–14 and Feb 19–26 use two blocks at KRW 110,000 Mon–Fri and KRW 130,000 Sat/Sun/holidays. Resort members pay KRW 20,000 less.",
        ("fee.note", "jp"): "12月運営案内基準の最高価格は250,000ウォンです。「最大27万ウォン」は最盛期（7・8月）の土・日・祝日料金です。全時間3名以上で、5日前までに5組未満の予約なら休場します。12月14日からは冬季運営に変わります。12/14〜2/5・2/10〜12・2/15〜18は1部制（09:50〜12:22）で一般100,000ウォン（月〜金）・120,000ウォン（土・日・祝）、2/6〜9・2/13〜14・2/19〜26は1・2部制で110,000ウォン（月〜金）・130,000ウォン（土・日・祝）です。リゾート会員は20,000ウォンずつ安くなります。",
        ("fee.weekday_text", "ko"): "월~목 160,000~180,000원 / 금 180,000~200,000원 (2026.12.01~13 적용, 티오프 시간별)",
        ("fee.weekday_text", "en"): "Mon–Thu KRW 160,000–180,000 / Fri KRW 180,000–200,000 (applies 2026.12.01–13, by tee-off time)",
        ("fee.weekday_text", "jp"): "月〜木 160,000〜180,000ウォン／金 180,000〜200,000ウォン（2026.12.01〜13適用、ティオフ時間帯別）",
        ("fee.weekend_text", "ko"): "토·일·공휴일 230,000~250,000원 (2026.12.01~13 적용, 티오프 시간별)",
        ("fee.weekend_text", "en"): "Sat, Sun and public holidays KRW 230,000–250,000 (applies 2026.12.01–13, by tee-off time)",
        ("fee.weekend_text", "jp"): "土・日・祝日 230,000〜250,000ウォン（2026.12.01〜13適用、ティオフ時間帯別）",
    },
    # 상대시간('오늘부터') → 날짜
    "kr-golf-0279": {
        ("fee.note", "ko"): "• 대영베이스 계열(모카CC·대영힐스·알프스대영)이에요\n• 보령베이스 콘도가 함께 있어요\n• 12월 1일부터 12월 그린피가 적용돼요\n• 3인은 주중 1만원·주말 1만 5천원을 더하고, 5인은 전화로 문의해 주세요",
        ("fee.note", "en"): "• Part of the Daeyeong Base group (Moka CC, Daeyeong Hills, Alps Daeyeong)\n• Boryeong Base condominium on site\n• December green fees apply from 1 December\n• Three players add KRW 10,000 on weekdays and KRW 15,000 at weekends; for five players please call",
        ("fee.note", "jp"): "• 大英ベース系列（モカCC・大英ヒルズ・アルプス大英）\n• 保寧ベースコンドミニアムが併設\n• 12月1日から12月のグリーンフィーが適用されます\n• 3名は平日1万・週末1万5千ウォン追加、5名は電話でお問い合わせください",
    },
    # 예약 채널 브랜드 노출 정리
    "kr-golf-0098": {
        ("cancel.open_cycle", "ko"): "약 3주 전부터 예약할 수 있어요(홈페이지·모바일·전화). 당일 예약도 비교적 쉬운 편이에요",
        ("cancel.open_cycle", "en"): "Bookable from about three weeks ahead (website, mobile, phone). Same-day booking is relatively easy.",
        ("cancel.open_cycle", "jp"): "約3週前から予約可能（ホームページ・モバイル・電話）。当日予約も比較的取りやすい方です",
    },
    "kr-golf-0409": {
        ("cancel.notes", "ko"): "공식 홈페이지·네이버·전화로 예약할 수 있어요",
        ("cancel.notes", "en"): "Book on the official website, Naver or by phone.",
        ("cancel.notes", "jp"): "公式ホームページ・ネイバー・電話で予約できます",
    },
    "kr-golf-0508": {
        ("cancel.notes", "ko"): "공식 홈페이지·네이버·전화로 예약할 수 있어요",
        ("cancel.notes", "en"): "Book on the official website, Naver or by phone.",
        ("cancel.notes", "jp"): "公式ホームページ・ネイバー・電話で予約できます",
        ("fee.note", "ko"): "공식 기본요금(1인·18홀) 기준이에요. 공개 예약채널 실거래 최저가는 평일 90,000원·주말 170,000원으로 공식 기본가보다 낮게 관측돼요(시즌·잔여석 할인). 2026.04.25에 18홀을 열었고 2026.09에 27홀을 완공했어요.",
        ("fee.note", "en"): "Based on the official base rate (per person, 18 holes). The lowest price observed on public booking channels is KRW 90,000 on weekdays and KRW 170,000 at weekends, below the official base rate (seasonal and last-seat discounts). 18 holes opened on 2026.04.25 and the remaining 27 holes were completed in 2026.09.",
        ("fee.note", "jp"): "公式基本料金（1人・18ホール）基準です。公開予約チャネルで観測された最安値は平日90,000ウォン・週末170,000ウォンで、公式基本料金より低く出ています（シーズン・残席割引）。2026.04.25に18ホールを開場し、2026.09に27ホールが完成しました。",
    },
    # 경쟁 채널 표기 제거 — 공식 요금만 남긴다
    "kr-golf-0446": {
        ("fee.weekend_text", "ko"): "210,000원",
        ("fee.weekend_text", "en"): "KRW 210,000",
        ("fee.weekend_text", "jp"): "210,000ウォン",
    },
    "kr-golf-0450": {
        ("fee.weekday_text", "ko"): "200,000원",
        ("fee.weekday_text", "en"): "KRW 200,000",
        ("fee.weekday_text", "jp"): "200,000ウォン",
        ("fee.weekend_text", "ko"): "260,000원",
        ("fee.weekend_text", "en"): "KRW 260,000",
        ("fee.weekend_text", "jp"): "260,000ウォン",
        ("ops.five_player.value", "ko"): "5인 라운딩 시 리무진 카트는 5인 1팀에 200,000원(4인 180,000원)이에요",
        ("ops.five_player.value", "en"): "For a five-player round the limousine cart costs KRW 200,000 per team of five (KRW 180,000 for four).",
        ("ops.five_player.value", "jp"): "5人ラウンド時のリムジンカートは5人1組200,000ウォン（4人180,000ウォン）です",
    },
    # 공지 요약 끝의 게시일 두 개를 뺀다
    "kr-golf-0288": {
        ("briefing.recent_notice_text", "ko"): "12월 이용요금과 예약 선오픈 일정을 공지했어요",
        ("briefing.recent_notice_text", "en"): "December fees and early booking dates were announced.",
        ("briefing.recent_notice_text", "jp"): "12月の利用料金と予約先行開放の日程を掲載しました。",
    },
    # 변동제 구장 요금 칸의 관측일 메타·상대 기간 정리
    "kr-golf-0239": {
        ("fee.weekday_text", "ko"): "변동제 — 실거래 최저 평일 4만원, 관측된 범위 4.9만~18.6만원(공개 예약 채널)",
        ("fee.weekday_text", "en"): "Dynamic pricing — lowest weekday transaction KRW 40,000; observed range KRW 49,000–186,000 (public booking channels)",
        ("fee.weekday_text", "jp"): "変動制 — 実取引最安 平日40,000ウォン、観測レンジ49,000〜186,000ウォン（公開予約チャネル）",
        ("fee.weekend_text", "ko"): "변동제 — 실거래 최저 주말 8만원",
        ("fee.weekend_text", "en"): "Dynamic pricing — lowest weekend transaction KRW 80,000",
        ("fee.weekend_text", "jp"): "変動制 — 実取引最安 週末80,000ウォン",
    },
    # 내부 조사 메모가 남은 요금 설명 — 문장으로 정리(영·일 기계 번역도 함께)
    "kr-golf-0456": {
        ("fee.note", "ko"): "700 G.C는 고정 요금표 없이 통합예약 실시간 그린피를 적용해요. 카트비는 공식 이용안내에 값이 없어 확인하지 못했어요. 캐디 배정이 필수이고 3인 플레이도 4인 요금이에요.",
        ("fee.note", "en"): "700 G.C uses live integrated-booking green fees instead of a fixed rate table. The cart fee is not listed in the official guide, so we could not confirm it. A caddie is assigned to every group, and three players are charged the four-player rate.",
        ("fee.note", "jp"): "700 G.Cは固定料金表がなく、統合予約のリアルタイムグリーンフィーを適用します。カート代は公式案内に記載がなく確認できませんでした。キャディの割り当てが必須で、3名でも4名料金です。",
    },
}


def set_path(node: dict, path: str, value) -> None:
    keys = path.split(".")
    cur = node
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    if value is None:
        cur.pop(keys[-1], None)
    else:
        cur[keys[-1]] = value


MACHINE_DATE_KEYS = {"checked_at", "verified_at", "as_of", "collected_at", "date", "from", "to", "reopen"}


def transform(obj, path, changes, cid, lang):
    if isinstance(obj, dict):
        return {k: transform(v, path + [str(k)], changes, cid, lang) for k, v in obj.items()}
    if isinstance(obj, list):
        return [transform(v, path + [str(i)], changes, cid, lang) for i, v in enumerate(obj)]
    if isinstance(obj, str):
        core = path[2:] if len(path) > 2 and path[0] == "i18n" else path
        if not is_visible(core) and tuple(core) not in (("fee", "weekday_text"), ("fee", "weekend_text")):
            return obj
        if core and (core[-1] in MACHINE_DATE_KEYS or core[-1].endswith("_at")):
            return obj
        new = obj
        if core[-1:] == ["recent_notice_text"]:
            new = strip_meta_paren(new)
        new = dot_dates(new)
        if core[-1:] == ["recent_notice_text"] and "\n" not in new:
            new = re.sub(r"\s+", " ", new).strip()
        if new != obj:
            changes.append(("date/meta", cid, lang, ".".join(core)))
        return new
    return obj


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(SOURCE, encoding="utf-8"))
    changes: list = []
    for course in doc["courses"]:
        cid = course["course_id"]
        for path, lang, value in [(p, l, v) for (p, l), v in MANUAL.get(cid, {}).items()]:
            node = get_node(course, lang)
            cur = node
            for k in path.split("."):
                cur = cur.get(k) if isinstance(cur, dict) else None
            if cur == value:
                continue
            set_path(node, path, value)
            changes.append(("manual", cid, lang, path))
        for lang in ("ko", "en", "jp"):
            node = get_node(course, lang)
            updated = transform(node, ([] if lang == "ko" else ["i18n", lang]), changes, cid, lang)
            if lang == "ko":
                course.clear()
                course.update(updated)
            else:
                course.setdefault("i18n", {})[lang] = updated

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
