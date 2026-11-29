#!/usr/bin/env python3
"""2026-11-29 1차 베이스라인 병합 — 540곳 관측최저가(`fee.market`) + 다국어(`i18n` EN/JP).

입력(외부 데이터 검수 수신본)
  1) all_540_market_baseline_20261129.json  `{ "<course_id>": { "fee": { "market": {...} } } }`
  2) all_540_i18n_baseline_20261129.json    `{ "<course_id>": { "i18n": { "en": {...}, "jp": {...} } } }`

병합 원칙
  - `fee.market` 만 병합한다. 공식 요금(`fee.weekday`·`fee.weekend`·`*_text`·`basis`)은 **손대지 않는다**.
    베이스라인이 함께 보낸 `fee.weekday`/`weekend` 보완값(주중 48·주말 53)은 `fee.market.weekday_min`/
    `weekend_min` 과 값이 100% 같아 중복이고, 그대로 덮으면 가산CC처럼 이미 공식 요금표가 있는 구장의
    공식 주말가(110,000원)를 관측가(75,000원)로 바꿔 버린다. 공란 구장의 화면 표시는 `app.ts` 의
    `feeView()` 가 `fee.market` 으로 대체하고 '관측 최저' 배지를 달므로 채우지 않아도 그대로 나온다.
  - `i18n` 은 구장 본문 번역 그대로 병합하되, 아래만 정리한다.
      · 값이 null·빈 문자열인 잎은 버린다(원문이 그대로 보이게).
      · 원문에 없는 경로(`course.kga` 등)의 잎은 버린다 — 단 `data:rules` 가 만드는 파생 필드
        (`cancel.parsed_open`·`cancel.parsed_cancel`·`cancel.weather_summary`)는 남긴다.
      · 다른 구장에서 확인된 동일 라벨(`master.type`·`region.sido_short`·`region.sigungu_name`)의
        번역을 빈 구장에 채운다(경기·충북 135곳이 라벨 번역 없이 들어옴).
      · 검수에서 잡힌 오역 4건 + 누락 1건은 아래 `FIX` 표의 값으로 바로잡는다.
      · 관측최저가의 출처(17종)와 사유(36종), 렌탈·딜리버리 안내(62종)는 화면에 그대로 나오는데
        베이스라인에 빠져 있어 아래 표(`MARKET_SOURCE`·`MARKET_NOTE`·`RENTAL_TEXT`)로 옮긴다.
        `fee.market.note` 의 기존 번역은 병합 전(예전) 시세 기준이라 내용이 틀려 지운다.
  - 원본 소스(`data/source/golf_courses_all_v29.json`)에 쓴다. `data/v29` 는 이 스크립트 뒤에
    `npm run data:build` 로 다시 만든다(그래야 `data:rules` 파생 필드와 순서가 맞는다).

실행
  python3 scripts/merge_market_i18n_baseline_2026_11_29.py <market.json> <i18n.json> [--apply]
  (--apply 없이 돌리면 미리보기만 한다)
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
VERSION = "2.9.18"
MASTER_VERSION = (
    "2.9.18 (2026-11-29 1차 베이스라인 — 540곳 관측최저가 fee.market · EN/JP i18n 병합)"
)

# data:rules 가 만드는 파생 경로 — 원문에 아직 없어도 번역을 남긴다
DERIVED_ROOTS = {("cancel", "parsed_open"), ("cancel", "parsed_cancel"), ("cancel", "weather_summary")}

# 검수에서 확인된 번역 결함(원문과 다른 내용이 들어간 곳) — 원문에 맞춰 고친다
FIX: dict[tuple[str, str, tuple[str, ...]], str] = {
    # 저울: 클럽(대여채) 70,000원 → 락커 10,000원 문장이 들어가 있었음
    ("kr-golf-0114", "en", ("rental", "fee_text")): "Club rental for 18 holes is KRW 70,000.",
    ("kr-golf-0114", "jp", ("rental", "fee_text")): "18ホールのクラブレンタルは70,000ウォンです。",
    # 80,000원 풀세트 → 120,000원으로 숫자가 달라져 있었음
    ("kr-golf-0202", "en", ("rental", "fee_text")): (
        "A full 18-hole set is KRW 80,000 (putter or driver KRW 20,000, golf shoes KRW 5,000 extra)."
    ),
    ("kr-golf-0202", "jp", ("rental", "fee_text")): (
        "18ホールのフルセットは80,000ウォンです（パター・ドライバーは20,000ウォン、ゴルフシューズは5,000ウォン別）。"
    ),
    # 클럽 대여 → 카트 대여 문장이 들어가 있었음
    ("kr-golf-0503", "en", ("rental", "fee_text")): (
        "Club rental is KRW 50,000 per set, or KRW 10,000 per club."
    ),
    ("kr-golf-0503", "jp", ("rental", "fee_text")): "クラブレンタルは1セット50,000ウォン、1本10,000ウォンです。",
    # 주말 요금 문구가 '공휴일은 주말 요금 적용'으로 바뀌어 금액(100,000~110,000원)이 사라져 있었음
    ("kr-golf-0340", "en", ("fee", "weekend_text")): "KRW 100,000–110,000 (December, rounds 1 and 2)",
    ("kr-golf-0340", "jp", ("fee", "weekend_text")): "100,000〜110,000ウォン（12月、1部・2部）",
    # 카트 세팅비 20,000원 문장이 빠져 있었음
    ("kr-golf-0063", "en", ("ops", "nocaddie")): (
        "No-caddy tee times are offered. Booking no-caddy means no caddie is assigned, and a cart "
        "setting fee of KRW 20,000 per team is added."
    ),
    ("kr-golf-0063", "jp", ("ops", "nocaddie")): (
        "セルフのティータイムを運営しています。セルフで予約するとキャディは付かず、1組につきカート"
        "セッティング代20,000ウォンが加算されます。"
    ),
}

# 렌탈·딜리버리 안내(rental.nearby_delivery) — 540곳이 같은 업체 8곳·권역 표기를 되풀이하므로
# 값 단위로 옮긴다(62종). 이 묶음이 EN/JP 화면에 남던 한국어의 대부분이었다.
RENTAL_TEXT = {
    "조건부": ("Conditional", "条件付き"),
    "미확인": ("Not verified", "未確認"),
    "정상 영업": ("Operating normally", "正常営業"),
    "더비 (The B)": ("The B", "The B（ザ・ビー）"),
    "12시간 기준 90,000원부터": ("From KRW 90,000 for 12 hours", "12時間基準90,000ウォンから"),
    "공식 안내로 해당 권역 이용이 확인됨": (
        "Confirmed available in this area by the operator's official notice",
        "公式案内で当該エリアの利用が確認済み"),
    "공식 안내상 해당 권역 서비스가 없음(예: '제주 전 지역' 전용으로만 안내)": (
        "The official notice does not cover this area (e.g. it only lists \"all of Jeju\")",
        "公式案内上、当該エリアのサービスはありません（例：「済州全地域」専用の案内のみ）"),
    "공식 안내상 가능하나 조건(수단·요금·현재 판매중지 등)이 붙어 있음. 조건은 basis/detail에 기재": (
        "Available per the official notice, but with conditions (method, price, currently suspended, etc.). Conditions are listed in basis/detail.",
        "公式案内上は可能ですが条件（手段・料金・販売停止中など）が付きます。条件はbasis/detailに記載。"),
    "공식 공개 안내에서 해당 항목에 대한 언급을 찾지 못함(추정하지 않음)": (
        "No mention of this item in the operator's public notice (not guessed)",
        "公式の公開案内に当該項目の記載が見つかりません（推測しません）"),
    "전화·문자·카카오톡 상담으로만 확인 가능한 항목(재고, 개별 견적, 권역별 실제 배송 가능 여부)은 '미확인'으로 남김": (
        "Items confirmable only by phone, text or KakaoTalk (stock, individual quotes, actual delivery by area) are left as \"not verified\".",
        "電話・SMS・カカオトークの相談でのみ確認できる項目（在庫、個別見積、エリア別の実際の配送可否）は「未確認」のままです。"),
    "해외 골퍼용 골프채 렌탈·딜리버리 업체. 같은 권역이라도 실제 배송 가능 여부·재고·견적은 전화 확인 필요.": (
        "Club rental and delivery for visiting golfers. Even within the same area, confirm actual delivery, stock and quotes by phone.",
        "海外ゴルファー向けのクラブレンタル・配送業者です。同じエリアでも実際の配送可否・在庫・見積は電話でご確認ください。"),
    "강남골프클럽렌탈": ("Gangnam Golf Club Rental", "江南ゴルフクラブレンタル"),
    "정상 영업(자사 블로그 최신 게시 2026-04-28)": (
        "Operating normally (latest post on their blog 2026-04-28)",
        "正常営業（自社ブログの最新投稿 2026-04-28）"),
    "골프채 세트 Sold Out — 현재 예약 불가": (
        "Club sets sold out — not bookable right now",
        "クラブセット Sold Out — 現在予約不可"),
    "동일(전지역 배송·별도 상담).": ("Same (delivery nationwide, separate consultation).", "同様（全地域配送・別途相談）。"),
    "수도권": ("Capital area", "首都圏"),
    "동탄·김포·시흥·용인·이천 24시간 무인픽업 매장 5곳 + 다마스 퀵/택배 배송. 홈페이지에 '강남·동탄·판교·수지·광교·분당', '시흥·배곧·인천·안산·송도', '이천·여주' 권역 표기.": (
        "Five 24-hour unmanned pickup stores (Dongtan, Gimpo, Siheung, Yongin, Icheon) plus Damas quick delivery and courier. Their site lists the areas \"Gangnam, Dongtan, Pangyo, Suji, Gwanggyo, Bundang\", \"Siheung, Baegot, Incheon, Ansan, Songdo\" and \"Icheon, Yeoju\".",
        "東灘・金浦・始興・龍仁・利川の24時間無人受取店5店＋ダマス（軽貨物）迅速配送・宅配。サイトには「江南・東灘・板橋・水枝・光教・盆唐」「始興・ベイゴッ・仁川・安山・松島」「利川・驪州」のエリア表記。"),
    "서울 서초구 거점 매장 주소 공개, 자사 블로그 '전지역 배송 가능' 안내.": (
        "Store address in Seocho-gu, Seoul is public; their blog says \"delivery to all regions\".",
        "ソウル瑞草区の拠点店舗の住所を公開、自社ブログで「全地域配送可能」と案内。"),
    "아피오즈 (Apioz)": ("Apioz", "アピオズ（Apioz）"),
    "서울 숙소 배송·공항 픽업 옵션 안내. 단 골프세트 Sold Out으로 현재 이용 불가.": (
        "Delivery to Seoul lodgings and airport pickup are offered, but the club sets are sold out and unavailable now.",
        "ソウル市内宿泊先への配送・空港受け取りのオプションあり。ただしクラブセットが Sold Out で現在利用不可。"),
    "예약 중단(Sold Out) — 골프채 세트 한정": (
        "Bookings paused (sold out) — club sets only",
        "予約停止（Sold Out）— クラブセット限定"),
    "경기도": ("Gyeonggi-do", "京畿道"),
    "매장·퀵 안내 없음. '전국 당일 배송' 표기 및 화물택배만 해당.": (
        "No store or quick-delivery information. Only \"same-day delivery nationwide\" and freight courier service.",
        "店舗・迅速配送の案内はなし。「全国当日配送」の表記と貨物宅配のみ。"),
    "영남": ("Yeongnam", "嶺南"),
    "부산점 24시간 무인픽업·반납(부산진구 양정동), 홈페이지에 '부산·경주·김해 부근' 표기. 그 외 경남·경북은 택배/퀵.": (
        "The Busan store offers 24-hour unmanned pickup and return (Yangjeong-dong, Busanjin-gu); the site says \"near Busan, Gyeongju and Gimhae\". Elsewhere in Gyeongnam and Gyeongbuk it is courier or quick delivery.",
        "釜山店は24時間無人受取・返却（釜山鎮区楊亭洞）、サイトに「釜山・慶州・金海付近」と表記。その他の慶南・慶北は宅配／迅速配送。"),
    "충청": ("Chungcheong", "忠清"),
    "호남": ("Honam", "湖南"),
    "강원": ("Gangwon", "江原"),
    "강원특별자치도": ("Gangwon Special Self-Governing Province", "江原特別自治道"),
    "매장·퀵 안내 없음. '전국 당일 배송' 표기와 화물택배(월~금, 2일 이상 무료)만 적용 가능. 권역별 확정 안내는 없음.": (
        "No store or quick-delivery information. Only \"same-day delivery nationwide\" and freight courier (Mon–Fri, free for two days or more) apply. No confirmed guidance by area.",
        "店舗・迅速配送の案内はなし。「全国当日配送」の表記と貨物宅配（月〜金、2日以上は無料）のみ。エリア別の確定案内はなし。"),
    "'전지역 배송 가능합니다(요금은 별도상담)' 문구만 있음. 권역별 확정 안내 없음.": (
        "Only the line \"delivery to all regions (rates by consultation)\". No confirmed guidance by area.",
        "「全地域配送可能（料金は別途相談）」とのみ記載。エリア別の確定案内はなし。"),
    "전 상품 판매기간 마감 — 현재 예약 불가": (
        "All products' sales period has ended — not bookable now",
        "全商品の販売期間終了 — 現在予約不可"),
    "경상북도": ("Gyeongsangbuk-do", "慶尚北道"),
    "전남광주통합특별시": ("Jeonnam-Gwangju Integrated Special City", "全南広州統合特別市"),
    "충청북도": ("Chungcheongbuk-do", "忠清北道"),
    "경상남도": ("Gyeongsangnam-do", "慶尚南道"),
    "충청남도": ("Chungcheongnam-do", "忠清南道"),
    "제주": ("Jeju", "済州"),
    "제주특별자치도": ("Jeju Special Self-Governing Province", "済州特別自治道"),
    "제주점 24시간 무인픽업 + '제주 전 지역 딜리버리 가능, 2개 이상 무료배송'(렌트비에 딜리버리 포함).": (
        "The Jeju store offers 24-hour unmanned pickup plus \"delivery anywhere in Jeju, free for two sets or more\" (delivery included in the rental fee).",
        "済州店は24時間無人受取＋「済州全地域へ配送可能、2セット以上は無料配送」（レンタル料に配送費込み）。"),
    "렌트존 (RENT ZONE)": ("RENT ZONE", "レントゾーン（RENT ZONE）"),
    "'제주 전 지역 배송·골프장 직접 배송·수거'를 홈페이지 첫 화면과 고객센터 FAQ에서 명시.": (
        "Their home page and support FAQ state \"delivery anywhere in Jeju, direct delivery to and pickup from courses\".",
        "ホームページのトップとカスタマーセンターFAQに「済州全地域へ配送・ゴルフ場へ直接配送・回収」と明記。"),
    "싸이골프 (Cygolf)": ("Cygolf", "サイゴルフ（Cygolf）"),
    "렌탈서비스 이용안내: '제주도 내 골프장 29곳 중 선택해 예약, 티오프 30분 전까지 배송'.": (
        "Rental guide: \"choose from 29 courses in Jeju when booking; delivered 30 minutes before tee-off\".",
        "レンタルサービスの案内：「済州島内のゴルフ場29か所から選んで予約、ティーオフ30分前までに配送」。"),
    "웹 정상 접속, 단 카탈로그·공지 갱신이 오래됨(공지 최신 2017년) — 예약 전 유선 확인 필요": (
        "The site is reachable, but the catalogue and notices are long out of date (latest notice 2017) — confirm by phone before booking",
        "サイトには正常に接続できますが、カタログ・お知らせの更新が古い（最新2017年）— 予約前に電話でご確認ください"),
    "카탈로그·공지 갱신 정체(공지 최신 2017년) — 예약 전 유선 확인 필요": (
        "Catalogue and notices not updated (latest notice 2017) — confirm by phone before booking",
        "カタログ・お知らせの更新が停滞（最新2017年）— 予約前に電話でご確認ください"),
    "스카이골프 (제주스카이골프 / SKY GOLF)": ("SKY GOLF (Jeju Sky Golf)", "スカイゴルフ（済州スカイゴルフ）"),
    "'제주 전지역 골프장으로 무료 배송/수거' 명시(파3·연습장·퍼블릭·호텔 불가).": (
        "States \"free delivery and pickup to courses across Jeju\" (not for par-3, practice ranges, public courses or hotels).",
        "「済州全地域のゴルフ場へ無料配送・回収」と明記（パー3・練習場・パブリック・ホテルは不可）。"),
    "이지제주": ("Easy Jeju", "イージー済州"),
    "골프장 직접배송·배송무료 구조는 확인되나 전 상품 판매기간 마감으로 현재 예약 불가.": (
        "Direct delivery to courses with free shipping is confirmed, but all products' sales periods have ended, so booking is unavailable now.",
        "ゴルフ場への直接配送・送料無料の仕組みは確認できますが、全商品の販売期間が終了しており現在予約不可。"),
    "예약 불가 — 전 상품 '판매대기/판매 기간 마감'": (
        "Not bookable — all products \"on hold / sales period ended\"",
        "予約不可 — 全商品「販売待ち／販売期間終了」"),
    "제주골프렌탈": ("Jeju Golf Rental", "済州ゴルフレンタル"),
    "매장 직접 수령은 확인(제주시 연동). 배송 서비스는 공개 안내가 없어 확인하지 못했어요.": (
        "In-store pickup is confirmed (Yeondong, Jeju City). No public notice covers delivery, so we could not verify it.",
        "店頭受け取りは確認済み（済州市連洞）。配送サービスは公開案内がなく確認できませんでした。"),
    "정상 영업(밴드 최근 활동 8시간 전)": (
        "Operating normally (last activity on their Band 8 hours ago)",
        "正常営業（バンドの最新活動は8時間前）"),
    "전북특별자치도": ("Jeonbuk Special Self-Governing Province", "全北特別自治道"),
    "인천광역시": ("Incheon", "仁川広域市"),
    "부산광역시": ("Busan", "釜山広域市"),
    "대구광역시": ("Daegu", "大邱広域市"),
    "울산광역시": ("Ulsan", "蔚山広域市"),
    "대전광역시": ("Daejeon", "大田広域市"),
    "세종특별자치시": ("Sejong", "世宗特別自治市"),
    "서울특별시": ("Seoul", "ソウル特別市"),
}

LABELS = (("type", ("master", "type")),
          ("sido", ("master", "region", "sido_short")),
          ("sigungu", ("master", "region", "sigungu_name")))

# 관측최저가 출처 라벨 — 화면에는 늘 보이므로 EN/JP 로 옮긴다(값이 유한하다)
MARKET_SOURCE = {
    "티픽골프장(실거래 관측)": ("Teepick Golf (observed transactions)", "ティーピックゴルフ（実取引の観測）"),
    "티픽골프장": ("Teepick Golf", "ティーピックゴルフ"),
    "인원 + 티픽 교차": ("Inwon + Teepick cross-check", "インワン＋ティーピック照合"),
    "확인된 부킹 시세 없음": ("No booking price found", "予約相場なし"),
    "티픽 예약·티픽골프장": ("Teepick booking · Teepick Golf", "ティーピック予約・ティーピックゴルフ"),
    "티픽골프장·카카오골프(실거래 관측)": (
        "Teepick Golf · Kakao Golf (observed transactions)",
        "ティーピックゴルフ・カカオゴルフ（実取引の観測）"),
    "인원(카카오골프·티스캐너 티타임)": (
        "Inwon (Kakao Golf · TeeScanner tee times)",
        "インワン（カカオゴルフ・ティースキャナーのティータイム）"),
    "인원(예약 채널 최저가)": ("Inwon (lowest on booking channels)", "インワン（予約チャネル最安値）"),
    "카카오골프(실거래 관측)": ("Kakao Golf (observed transactions)", "カカオゴルフ（実取引の観測）"),
    "공개 예약 시세 없음(회원제)": ("No public booking price (members only)", "公開予約の相場なし（会員制）"),
    "공개 예약 채널 실거래 관측(티픽)": (
        "Observed transactions on public booking channels (Teepick)",
        "公開予約チャネルの実取引観測（ティーピック）"),
    "티픽골프장(등급 기준 추정)": ("Teepick Golf (estimated from grade)", "ティーピックゴルフ（格付け基準の推定）"),
    "공개 예약 시세 없음": ("No public booking price", "公開予約の相場なし"),
    "티픽 예약": ("Teepick booking", "ティーピック予約"),
    "티픽골프장(최근 실측 시간대)": ("Teepick Golf (recent measured tee times)", "ティーピックゴルフ（最近の実測時間帯）"),
    "골프덕(골프몬·골팡 최저가)": ("GolfDuck (Golfmon · Golfpang lowest)", "ゴルフダック（ゴルフモン・ゴルフパン最安値）"),
    "폐업(시세 없음)": ("Closed (no market price)", "閉業（相場なし）"),
    "공식 요금표(참고)": ("Official rate card (reference)", "公式料金表（参考）"),
}

# 관측값 없이 사유(note)만 있는 구장의 문구 — 화면에 그대로 나오므로 EN/JP 를 붙인다
MARKET_NOTE = {
    "지금 확인한 공개 예약 채널에는 올라온 티가 없어 시세를 확인하지 못했어요.": (
        "No tee times are listed on the public booking channels we checked, so we could not confirm a market price.",
        "今回確認した公開予約チャネルにはティーが出ておらず、相場を確認できませんでした。"),
    "회원제 골프장이라 공개 예약 채널에 올라온 티가 없어 시세를 확인하지 못했어요.": (
        "This is a members-only course, so no tee times are listed on public booking channels and we could not confirm a market price.",
        "会員制ゴルフ場のため公開予約チャネルにティーが出ておらず、相場を確認できませんでした。"),
    "개장을 준비 중인 구장이라 아직 그린피 시세가 없어요.": (
        "This course is preparing to open, so there is no green-fee market price yet.",
        "開場準備中のゴルフ場のため、まだグリーンフィーの相場がありません。"),
    "오늘 공개 부킹 목록에 티가 없어 시세를 확인하지 못했어요.": (
        "No tee times were listed in today's public booking lists, so we could not confirm a market price.",
        "本日の公開予約リストにティーがなく、相場を確認できませんでした。"),
    "회원제 골프장이라 공개 예약 시세가 없어요. 공식 요금표로 안내해 드려요.": (
        "This members-only course has no public booking price, so please refer to the official rate card.",
        "会員制ゴルフ場のため公開予約の相場はありません。公式料金表をご参照ください。"),
    "공시가 아닌 최근 관측 실거래 최저가": (
        "Lowest recently observed transaction price, not a published rate",
        "公表料金ではなく、最近観測された実取引の最安値"),
    "공사를 진행 중인 구장이라 아직 개장 전이에요.": (
        "This course is under construction and has not opened yet.",
        "工事中のゴルフ場で、まだ開場前です。"),
    "군부대 체력단련장이라 공개 예약이 없어 부킹 시세를 확인할 수 없어요. 그린피는 공식 요금표를 봐 주세요.": (
        "This is a military fitness-centre course with no public booking, so a booking price cannot be confirmed. Please see the official rate card for green fees.",
        "軍部隊の体力鍛錬場のため公開予約がなく、予約相場を確認できません。グリーンフィーは公式料金表をご覧ください。"),
    "공개 예약 채널에 시세가 없어요. 공식 요금표로 안내해 드려요.": (
        "No market price is available on public booking channels, so please refer to the official rate card.",
        "公開予約チャネルに相場がありません。公式料金表をご参照ください。"),
    "회원제 구장이라 공개 부킹 목록에 시세가 없어요. 그린피는 공식 요금표를 봐 주세요.": (
        "This members-only course has no price in public booking lists. Please see the official rate card for green fees.",
        "会員制ゴルフ場のため公開予約リストに相場がありません。グリーンフィーは公式料金表をご覧ください。"),
    "회원제 골프장이라 공개 예약 시세와 공식 요금표가 모두 없어요. 예약 전에 골프장에 확인해 주세요.": (
        "This members-only course has neither a public booking price nor an official rate card. Please check with the course before booking.",
        "会員制ゴルフ場で、公開予約の相場も公式料金表もありません。予約前にゴルフ場へご確認ください。"),
    "퍼블릭 코스는 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "The public course is not listed separately in public booking lists, so we could not confirm a market price.",
        "パブリックコースは公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "전남 곡성 광주CC는 공개 예약 채널에 올라온 티가 없어 시세를 확인하지 못했어요. 같은 이름의 경기 광주시 구장과는 다른 곳이에요.": (
        "Gwangju CC in Gokseong, Jeonnam has no tee times on public booking channels, so we could not confirm a market price. It is a different course from the one in Gwangju City, Gyeonggi.",
        "全南 谷城の広州CCは公開予約チャネルにティーがなく、相場を確認できませんでした。京畿道 広州市の同名ゴルフ場とは別の施設です。"),
    "2025년 8월에 영업을 종료한 구장이라 예약 시세가 없어요.": (
        "This course closed in August 2025, so there is no booking market price.",
        "2025年8月に営業を終了したゴルフ場のため、予約相場がありません。"),
    "지금 확인한 공개 예약 채널에는 올라온 티가 없어 시세를 확인하지 못했어요. 인천 영종의 베르힐CC와는 다른 구장이에요.": (
        "No tee times are listed on the public booking channels we checked, so we could not confirm a market price. It is a different course from Berhil CC in Yeongjong, Incheon.",
        "今回確認した公開予約チャネルにはティーがなく、相場を確認できませんでした。仁川 永宗のベルヒルCCとは別のゴルフ場です。"),
    "지금 확인한 공개 예약 채널에는 올라온 티가 없어 시세를 확인하지 못했어요. 골프존카운티 송도와는 다른 구장이에요.": (
        "No tee times are listed on the public booking channels we checked, so we could not confirm a market price. It is a different course from Golfzon County Songdo.",
        "今回確認した公開予約チャネルにはティーがなく、相場を確認できませんでした。ゴルフゾンカウンティ松島とは別のゴルフ場です。"),
    "지금 확인한 공개 예약 채널에는 올라온 티가 없어 시세를 확인하지 못했어요. 골프존카운티 안성W와는 다른 구장이에요.": (
        "No tee times are listed on the public booking channels we checked, so we could not confirm a market price. It is a different course from Golfzon County Anseong W.",
        "今回確認した公開予約チャネルにはティーがなく、相場を確認できませんでした。ゴルフゾンカウンティ安城Wとは別のゴルフ場です。"),
    "지금 확인한 공개 예약 채널에는 올라온 티가 없어 시세를 확인하지 못했어요. 최근 등록된 최저가는 19만원이에요.": (
        "No tee times are listed on the public booking channels we checked, so we could not confirm a market price. The most recently posted low was KRW 190,000.",
        "今回確認した公開予約チャネルにはティーがなく、相場を確認できませんでした。最近登録された最安値は19万ウォンです。"),
    "아직 실거래 기록이 적어서 등급 기준으로 추정한 참고가가 18.5만 원이에요. 실제 예약 가격과 다를 수 있어요.": (
        "Transaction records are still thin, so this KRW 185,000 is an estimate from the course grade. It may differ from the actual booking price.",
        "実取引の記録がまだ少ないため、格付け基準で推定した参考価格は18.5万ウォンです。実際の予約価格と異なる場合があります。"),
    "아직 실거래 기록이 적어서 등급 기준으로 추정한 참고가가 20만 원이에요. 실제 예약 가격과 다를 수 있어요.": (
        "Transaction records are still thin, so this KRW 200,000 is an estimate from the course grade. It may differ from the actual booking price.",
        "実取引の記録がまだ少ないため、格付け基準で推定した参考価格は20万ウォンです。実際の予約価格と異なる場合があります。"),
    "아직 실거래 기록이 적어서 등급 기준으로 추정한 참고가가 21만 원이에요. 실제 예약 가격과 다를 수 있어요.": (
        "Transaction records are still thin, so this KRW 210,000 is an estimate from the course grade. It may differ from the actual booking price.",
        "実取引の記録がまだ少ないため、格付け基準で推定した参考価格は21万ウォンです。実際の予約価格と異なる場合があります。"),
    "아직 실거래 기록이 적어서 등급 기준으로 추정한 참고가가 23.3만 원이에요. 실제 예약 가격과 다를 수 있어요.": (
        "Transaction records are still thin, so this KRW 233,000 is an estimate from the course grade. It may differ from the actual booking price.",
        "実取引の記録がまだ少ないため、格付け基準で推定した参考価格は23.3万ウォンです。実際の予約価格と異なる場合があります。"),
    "공개된 예약 시세와 공식 요금표가 모두 없어요. 예약 전에 골프장에 확인해 주세요.": (
        "There is neither a public booking price nor an official rate card. Please check with the course before booking.",
        "公開予約の相場も公式料金表もありません。予約前にゴルフ場へご確認ください。"),
    "폐업한 구장이라 시세가 없어요. 영업을 다시 시작하면 그때 새로 채울게요.": (
        "This course has closed, so there is no market price. We will fill it in again if it reopens.",
        "閉業したゴルフ場のため相場がありません。営業を再開したら改めて反映します。"),
    "회원제·대중제가 섞인 구장이라 공개 부킹 사이트에 최저가가 따로 올라오지 않았어요. 대중제 코스 그린피는 공식 요금표를 봐 주세요.": (
        "This site mixes members-only and public courses, so no single lowest price appears on public booking sites. Please see the official rate card for the public-course green fees.",
        "会員制とパブリックが混在する施設のため、公開予約サイトに単一の最安値が出ていません。パブリックコースのグリーンフィーは公式料金表をご覧ください。"),
    "설해원 안의 별도 코스라 개별 부킹 시세가 공개되지 않았어요. 그린피는 공식 요금표를 봐 주세요.": (
        "This is a separate course inside Seolhaeone, so no individual booking price is published. Please see the official rate card for green fees.",
        "ソルヘウォン内の別コースのため、個別の予約相場が公開されていません。グリーンフィーは公式料金表をご覧ください。"),
    "오늘 공개 부킹 목록에 티가 없어 시세를 확인하지 못했어요. 최근 관측된 그린피는 1부 26만원, 2부 21만원이었어요.": (
        "No tee times were listed in today's public booking lists, so we could not confirm a market price. Recently observed green fees were KRW 260,000 for round 1 and KRW 210,000 for round 2.",
        "本日の公開予約リストにティーがなく、相場を確認できませんでした。最近観測されたグリーンフィーは1部26万ウォン、2部21万ウォンでした。"),
    "오투리조트 코스가 한 목록에 함께 올라와 있어 코스별 최저가를 나눠 확인하지 못했어요. 그린피는 공식 요금표를 봐 주세요.": (
        "The O2 Resort courses are listed together, so we could not separate the lowest price by course. Please see the official rate card for green fees.",
        "O2リゾートのコースが一つのリストにまとまって掲載されているため、コース別の最安値を分けて確認できませんでした。グリーンフィーは公式料金表をご覧ください。"),
    "700골프클럽은 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "700 Golf Club is not listed separately in public booking lists, so we could not confirm a market price.",
        "700ゴルフクラブは公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "9홀 대중골프장은 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "The nine-hole public course is not listed separately in public booking lists, so we could not confirm a market price.",
        "9ホールのパブリックゴルフ場は公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "대중골프장은 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "The public course is not listed separately in public booking lists, so we could not confirm a market price.",
        "パブリックゴルフ場は公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "마운틴 코스는 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "The mountain course is not listed separately in public booking lists, so we could not confirm a market price.",
        "マウンテンコースは公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "오너스 코스는 공개 부킹 목록에 따로 올라오지 않아 시세를 확인하지 못했어요.": (
        "The owner's course is not listed separately in public booking lists, so we could not confirm a market price.",
        "オーナーズコースは公開予約リストに別掲されないため、相場を確認できませんでした。"),
    "오늘 공개 부킹 목록에 티가 없어 시세를 확인하지 못했어요. 최근 관측된 그린피는 1부 5.1만~10.1만원, 2부 6.1만~10.1만원 범위에서 거래됐어요.": (
        "No tee times were listed in today's public booking lists, so we could not confirm a market price. Recently observed green fees traded between KRW 51,000 and 101,000 for round 1, and KRW 61,000 and 101,000 for round 2.",
        "本日の公開予約リストにティーがなく、相場を確認できませんでした。最近観測されたグリーンフィーは1部5.1万〜10.1万ウォン、2部6.1万〜10.1万ウォンの範囲で取引されました。"),
    "지금은 운영을 멈춘 구장이라 부킹 시세가 없어요.": (
        "This course has suspended operations, so there is no booking market price.",
        "現在は営業を停止しているゴルフ場のため、予約相場がありません。"),
    "추진이 취소된 구장이라 그린피 시세가 없어요.": (
        "This course project was cancelled, so there is no green-fee market price.",
        "計画が中止されたゴルフ場のため、グリーンフィーの相場がありません。"),
}


def load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get(obj, path):
    cur = obj
    for key in path:
        if isinstance(cur, dict):
            cur = cur.get(key)
        elif isinstance(cur, list) and isinstance(key, int) and 0 <= key < len(cur):
            cur = cur[key]
        else:
            return None
    return cur


def exists(obj, path) -> bool:
    """경로가 원문에 실제로 있는가(값이 null 이어도 키가 있으면 True)."""
    cur = obj
    for key in path:
        if isinstance(cur, dict):
            if key not in cur:
                return False
            cur = cur[key]
        elif isinstance(cur, list) and isinstance(key, int) and 0 <= key < len(cur):
            cur = cur[key]
        else:
            return False
    return True


def prune(node, base, path: tuple, dropped: collections.Counter):
    """번역 트리에서 쓸 수 없는 잎을 걷어낸다."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            sub = path + (key,)
            if isinstance(value, (dict, list)):
                child = prune(value, base, sub, dropped)
                if child not in ({}, []):
                    out[key] = child
                continue
            if value is None or (isinstance(value, str) and not value.strip()):
                dropped["empty"] += 1
                continue
            if not exists(base, sub) and sub[:2] not in DERIVED_ROOTS:
                dropped[".".join(map(str, sub))] += 1
                continue
            out[key] = value
        return out
    if isinstance(node, list):
        base_list = get(base, path) if path else None
        out_list = []
        for i, value in enumerate(node):
            sub = path + (i,)
            if isinstance(value, (dict, list)):
                child = prune(value, base, sub, dropped)
                if child not in ({}, []):
                    out_list.append(child)
                continue
            if value is None or (isinstance(value, str) and not value.strip()):
                dropped["empty"] += 1
                continue
            if isinstance(base_list, list) and i >= len(base_list):
                dropped["array-overflow"] += 1
                continue
            out_list.append(value)
        return out_list
    return node


def translate_by_value(base, node, value_map, path=()):
    """base(한국어 원문) 구조를 따라가며 value_map 에 있는 문자열만 번역 트리로 만든다."""
    if isinstance(base, dict):
        out = {}
        for key, value in base.items():
            if isinstance(value, (dict, list)):
                child = translate_by_value(value, (node or {}).get(key) if isinstance(node, dict) else None, value_map, path + (key,))
                if child:
                    out[key] = child
            elif isinstance(value, str) and value.strip() in value_map:
                out[key] = value_map[value.strip()]
        return out
    if isinstance(base, list):
        out = []
        for i, value in enumerate(base):
            child = translate_by_value(value, node[i] if isinstance(node, list) and i < len(node) else None, value_map, path + (i,))
            out.append(child)
        return out
    return None


def deep_update(target, patch):
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            deep_update(target[key], value)
        else:
            target[key] = value
    return target


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("market")
    ap.add_argument("i18n")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    src = load(SOURCE)
    market = load(args.market)
    trans = load(args.i18n)
    courses = {c["course_id"]: c for c in src["courses"]}
    print(f"원본 {len(courses)}곳 · 관측최저가 {len(market)}곳 · 번역 {len(trans)}곳")
    missing = [k for k in market if k not in courses] + [k for k in trans if k not in courses]
    if missing:
        print("원본에 없는 id:", missing[:10])
        return 2

    # 1) 다른 구장에서 확인된 라벨 번역 사전(최빈값)
    label_map: dict[tuple[str, str], dict[str, collections.Counter]] = {
        kind: {"en": collections.Counter(), "jp": collections.Counter()}
        for kind, _ in LABELS
    }
    for cid, rec in trans.items():
        ko = courses[cid]
        for kind, path in LABELS:
            key = get({**ko, "master": ko.get("master") or {}}, path)
            if not isinstance(key, str) or not key.strip():
                continue
            for lang in ("en", "jp"):
                val = get(rec["i18n"].get(lang) or {}, path)
                if isinstance(val, str) and val.strip():
                    label_map[kind][lang][(key.strip(), val.strip())] += 1
    label_best: dict[str, dict[str, dict[str, str]]] = {
        kind: {"en": {}, "jp": {}} for kind, _ in LABELS
    }
    for kind, _ in LABELS:
        for lang in ("en", "jp"):
            by_key: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
            for (ko_key, val), n in label_map[kind][lang].items():
                by_key[ko_key][val] += n
            for ko_key, counter in by_key.items():
                label_best[kind][lang][ko_key] = counter.most_common(1)[0][0]

    stats = collections.Counter()
    dropped = collections.Counter()
    label_filled = collections.Counter()
    out_courses = []
    for course in src["courses"]:
        cid = course["course_id"]
        course = copy.deepcopy(course)

        # fee.market — 8키 전량 교체(베이스라인이 오늘자 최신 관측치다)
        patch_market = ((market.get(cid) or {}).get("fee") or {}).get("market")
        if isinstance(patch_market, dict):
            # '공식 요금표(참고)'뿐인 19곳: 값이 공식 요금과 같은데 '관측 최저'로 보이면 오해다.
            # 공식 카드가 이미 같은 값을 보여주므로 블록을 넣지 않는다.
            if "공식 요금표" in str(patch_market.get("source") or ""):
                # 앞선 베이스라인이 남긴 시세 블록도 함께 걷어낸다(공식값 복제·낡은 사유만 남지 않게)
                if (course.get("fee") or {}).pop("market", None) is not None:
                    stats["market-drop-stale"] += 1
                stats["market-skip-official"] += 1
            else:
                fee = course.setdefault("fee", {})
                if fee.get("market") != patch_market:
                    stats["market-write"] += 1
                fee["market"] = copy.deepcopy(patch_market)
                stats["market"] += 1

        # i18n
        rec = (trans.get(cid) or {}).get("i18n") or {}
        i18n = {}
        for lang in ("en", "jp"):
            tree = rec.get(lang)
            if not isinstance(tree, dict):
                continue
            tree = prune(copy.deepcopy(tree), course, (), dropped)
            # 라벨 보완 — 원문에 있는데 번역이 비어 있는 라벨만 채운다
            for kind, path in LABELS:
                ko_key = get(course, path)
                if not isinstance(ko_key, str) or not ko_key.strip():
                    continue
                if get(tree, path):
                    continue
                fill = label_best[kind][lang].get(ko_key.strip())
                if not fill:
                    continue
                node = tree
                for key in path[:-1]:
                    node = node.setdefault(key, {})
                    if not isinstance(node, dict):
                        node = None
                        break
                if isinstance(node, dict):
                    node[path[-1]] = fill
                    label_filled[f"{kind}.{lang}"] += 1
            # fee.market — 베이스라인의 note 번역은 병합 전(예전) 시세 문구라 내용이 맞지 않는다.
            # 출처(source)는 늘 보이고 값이 유한하니 옮기고, 사유(note)는 값이 없는 구장만 옮긴다.
            fee_tree = tree.get("fee")
            if isinstance(fee_tree, dict):
                fee_tree.pop("market", None)
            mk = (course.get("fee") or {}).get("market") or {}
            if mk:
                source_ko = str(mk.get("source") or "").strip()
                note_ko = str(mk.get("note") or "").strip()
                target = {"source": None, "note": None}
                if source_ko in MARKET_SOURCE:
                    target["source"] = MARKET_SOURCE[source_ko][0 if lang == "en" else 1]
                if mk.get("weekday_min") is None and mk.get("weekend_min") is None:
                    if note_ko in MARKET_NOTE:
                        target["note"] = MARKET_NOTE[note_ko][0 if lang == "en" else 1]
                if any(target.values()):
                    node = tree.setdefault("fee", {})
                    if isinstance(node, dict):
                        block = {k: v for k, v in target.items() if v}
                        node["market"] = block
                        label_filled[f"market.{lang}"] += 1
            # 렌탈·딜리버리 안내 — 값 단위 번역(업체 8곳·권역 표기가 540곳에 반복된다)
            nd_base = (course.get("rental") or {}).get("nearby_delivery")
            if isinstance(nd_base, dict):
                nd_tr = translate_by_value(nd_base, (tree.get("rental") or {}).get("nearby_delivery"),
                                           {k: v[0 if lang == "en" else 1] for k, v in RENTAL_TEXT.items()})
                if nd_tr:
                    rental_tree = tree.setdefault("rental", {})
                    if isinstance(rental_tree, dict):
                        deep_update(rental_tree, {"nearby_delivery": nd_tr})
                        label_filled[f"rental.{lang}"] += 1
            i18n[lang] = tree
        if i18n:
            course["i18n"] = i18n
            stats["i18n"] += 1
        out_courses.append(course)

    # 검수 결함 수정
    fixed = 0
    for course in out_courses:
        cid = course["course_id"]
        for (fix_cid, lang, path), value in FIX.items():
            if fix_cid != cid:
                continue
            tree = course.setdefault("i18n", {}).setdefault(lang, {})
            node = tree
            for key in path[:-1]:
                node = node.setdefault(key, {})
            node[path[-1]] = value
            fixed += 1

    print(f"fee.market {stats['market']}곳(공식 참고 제외 {stats['market-skip-official']}곳) · i18n {stats['i18n']}곳 · "
          f"라벨 보완 {sum(label_filled.values())}건 · 결함 수정 {fixed}건")
    print("걷어낸 잎:", {k: v for k, v in dropped.most_common(8)})
    if not args.apply:
        print("(미리보기 — 쓰지 않았습니다)")
        return 0

    src["courses"] = out_courses
    src["dataset"]["version"] = VERSION
    src["dataset"]["master_version"] = MASTER_VERSION
    src["dataset"]["built_at"] = "2026-11-29T13:30:00+09:00"
    with open(SOURCE, "w", encoding="utf-8") as f:
        json.dump(src, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"저장: {os.path.relpath(SOURCE, ROOT)} ({os.path.getsize(SOURCE) / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
