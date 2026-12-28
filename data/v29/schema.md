# CourseBrief 데이터 스키마 (v29)

전국 골프장 **540곳**을 웹·앱에서 바로 불러 쓸 수 있게 나눈 정적 데이터 묶음입니다.
원본은 「전국 골프장 통합 데이터셋 v2.9」 단일 JSON이며, 이 디렉터리는 그것을 **목록용 경량 인덱스 + 구장별 상세**로 분할한 결과입니다.

- 스키마 버전: `coursebrief/v29-index-1` (구장 상세는 `stage2c/1.0` 12키)
- 기준일: 2026-11-26
- 구성: 상세 7개 영역 **515곳** + 마스터 요약 **25곳**(건설중·미착공) = **540곳**
- 출처: 문화체육관광부 「전국 골프장 현황」(2024-12-31 기준, 공공데이터포털·이용허락범위 제한 없음), 대한골프협회(KGA) 코스레이팅(2026-11-25 조회), 각 골프장 공식 홈페이지·공지·요금표 수집분
- 요금·운영 정보는 **참고값**입니다. 예약·결제 전 공식 채널에서 최종 확인하세요.

---

## 1. 파일 구조

```
data/v29/
├── index.json              540곳 경량 인덱스 (목록·검색·필터용, 약 200KB)
├── courses/{course_id}.json 구장별 상세 540개 (12키, 상세 없으면 master만)
├── clusters.json           시설 클러스터 28개 (같은 부지 복수 코스)
├── alerts.json             휴장·에어레이션·요금 변경 통합 캘린더(M3) — 99건
├── booking_rules.json      취소 마감·예약 오픈 계산용 요약(H2·H3) — 454곳
├── sido.json               시도 코드·건수 (17개)
├── rental_providers.json   클럽 렌탈·딜리버리 업체 8곳
├── price_history.json      그린피 스냅샷 이력(L2) — 값이 바뀐 날만 기록
├── weather_history/YYYY-MM.json      일일 날씨 이력(L3) — 날짜·구장별 관측(어제)·예보(오늘)
├── market_price_history/YYYY-MM.json 일일 관측최저가 이력(L3) — 날씨와 같은 날짜·구장 키로 조인
├── rental_deliveries.md    렌탈 시장 조사 원문
└── schema.md               이 문서
```

`course_id`는 `kr-golf-NNNN` 형식의 불변 식별자입니다. 번호는 0001~0544 범위에 흩어져 있는데(540개), 중복 등록이 확인되어 병합된 구장의 번호가 비어 있기 때문입니다. **번호의 연속성을 가정하지 마세요.**

---

## 2. index.json

```jsonc
{
  "dataset": {
    "name": "CourseBrief 정적 데이터 인덱스",
    "version": "v29",
    "schema": "coursebrief/v29-index-1",
    "built_at": "2026-11-26T20:20:00+09:00",
    "source_dataset": "전국 골프장 통합 데이터셋",
    "source_version": "2.9",
    "counts": { "total": 540, "with_detail": 515, "master_only": 25,
                "operating": 512, "suspended": 1, "closed": 2,
                "under_construction": 5, "planned": 19, "cancelled": 1 },
    "fields": { /* 필드 설명(자가 문서화) */ }
  },
  "sido":    [ { "code": "41", "name": "경기도", "short": "경기", "count": 151 }, … ],
  "clusters":[ { "id": "F020", "name": "익산컨트리클럽", "members": ["익산컨트리클럽","상떼힐CC"], "basis": "…", "relationship": "…" }, … ],
  "courses": [ /* 아래 레코드 540개 */ ]
}
```

### courses[] 레코드

| 필드 | 타입 | 설명 |
| --- | --- | --- |
| `id` | string | `kr-golf-NNNN` |
| `name` | string | 대표 명칭 |
| `aliases` | string[]? | 이명·구 명칭. 검색 보조용(없으면 필드 자체가 없음) |
| `sido` / `sido_code` | string | 시도 약칭 / 행정표준코드 |
| `sigungu` | string | 시군구 |
| `status` | enum | `operating` `suspended` `closed` `under_construction` `planned` `cancelled` |
| `status_label` / `status_note` | string? | 비영업 구장에만 존재. 사유·기간 |
| `holes` | number? | 총 홀수 |
| `type` | string? | `회원제` `대중제` `비회원제` |
| `cluster` | string? | 시설 클러스터 ID(`F001`~). 같은 부지 복수 코스 묶음 |
| `green_fee` | object? | 아래 참조. 값이 없으면 필드 없음 |
| `lat` / `lng` | number? | WGS84 |
| `tel` | string? | 대표 전화(골프장이 공개한 번호) |
| `homepage` | string? | 공식 홈페이지 |
| `detail` | boolean | `true`면 `courses/{id}.json` 에 12키 상세 존재 |

`green_fee` — 1인 비회원 기준(기본 18홀):

| 필드 | 설명 |
| --- | --- |
| `weekday` / `weekend` | 그린피(원). 주말은 토·일·공휴일 기준 |
| `basis` | `official` = 공식 요금표 값, `market` = 공개 예약채널의 최근 관측 실거래 최저가 |
| `as_of` | 공식 값 확인일(`YYYY-MM-DD`) |
| `holes` | **금액이 매겨진 라운드 홀수** — 18홀이면 필드 없음, 9·12·8·6홀은 그 값, `null` 은 홀수 기준 미확인 |

> `basis: "market"` 은 공시가가 아니라 **관측된 최저가**입니다. 정상가와 다를 수 있으니 화면에서는 "실거래 최저"로 표기하세요.
> `closed`·`suspended` 구장의 `green_fee` 는 마지막 확인값입니다. **예약 가능한 가격으로 표시하면 안 됩니다.**

#### 요금 기준 홀수(`fee.holes` · `green_fee.holes`) — 2026-12-01

9홀·12홀 구장은 같은 코스를 두 바퀴 돌아 18홀을 치거나, 9홀만 치고 요금을 매깁니다. **금액이 어느 쪽 기준인지는
구장마다 다르고 요금표에 적혀 있지 않은 곳도 있어**, 화면이 "1인 · 18홀 · 비회원"으로 고정하면 9홀 요금이 18홀 요금처럼 보입니다
(예: 포천아도니스 대중골프장 45,000원).

- `fee.holes` = 금액이 매겨진 라운드 홀수. **없으면 18홀**(27·36·45홀 구장의 1라운드도 18홀), `null` 이면 홀수 기준 미확인.
- 18홀이 아닌 307곳(18홀 미만 102곳 + 27홀 이상 205곳)을 전수 확인(공식 요금표·요금 문구 대조)한 결과:
  **9홀 기준 18곳 · 6·8·12홀 전용 4곳 · 미확인 14곳**. 18홀 미만 나머지 66곳은 18홀(9홀 2회) 기준이고,
  27홀 이상 205곳은 1라운드가 18홀이라 필드를 넣지 않았다(합계 271곳).
- 화면 규칙: 기준 홀수를 히어로·요금 카드·계산기·비교표에 그대로 쓰고, `null` 이면 홀수를 빼고 금액만 보여 준다.
  계산기는 그 홀수로 시작하며, 9홀 요금이 요금표에 따로 있으면 9홀 토글을 낸다.
- 갱신: `python3 scripts/apply_fee_holes_2026_12_01.py` → `npm run data:build` → `npm run data:rules`

### 요약 필드 (상세를 열지 않고 카드·정렬에 쓰는 값)

| 필드 | 타입 | 설명 |
| --- | --- | --- |
| `par` / `length` | number? | 파 · 전장(m, 18홀 기준) |
| `cart` / `caddie` | number? | 카트·캐디피(원) — 상세 요금 값이 있을 때만. 카트는 `cart_unit` 단위를 따른다(캐디피는 팀 기준) |
| `cart_unit` | string | 카트비 청구 단위 — `per_person`(1인당) · `per_team`(팀당) · `included`(그린피에 포함) · `unknown`(미확인) |
| `tags` | string? | 카드 배지 코드 `n`노캐디 `2`2인 `y`야간 `s`사우나 `l`숙박 `h`셔틀 `p`연습장 `f`식당 |
| `rating` / `reviews` | number? | 라운더 평가(10점) · 집계 건수 |
| `notice` | string? | 최근 운영 공지 날짜(`YYYY-MM-DD`). 상품·게시판 머리글은 제외 |
| `alert` | boolean? | `true`면 확인이 필요한 운영 알림(휴장·공사 등) 존재 |
| `cov` | number? | 7개 영역 평균 정보 충실도(0~100) |
| `slope` | object? | **KGA 대표 슬로프 레이팅**(L3) — `{ value, tee, combos }`. 없으면 필드 자체가 없음 |

`slope` 의 대표값 규칙 — KGA 코스레이팅은 18홀 조합 × 티 × 성별 단위라 그대로는 정렬할 수 없습니다.

1. **남자 `Regular` 티**의 슬로프를 18홀 조합별로 모아 **평균**합니다(`tee` 에 실제 티 이름, `combos` 에 쓴 조합 수).
2. `Regular` 라는 이름의 남자 티가 없으면 **남자 티 슬로프의 중앙값**을 씁니다(`tee: "median"`).
3. 여자부 티는 섞지 않습니다(레이팅 기준이 다름). 값이 40~160 범위를 벗어나거나 티 표가 없는 구장은 **필드를 넣지 않습니다** — 0 으로 채우지 않습니다.

> 현재 커버리지: KGA 코스레이팅 보유 265곳 중 **티 표(성별·슬로프 값)까지 있는 147곳**에만 `slope` 가 있습니다(나머지 118곳은 코스 이름만 있는 조합 문자열).
> 갱신: `python3 scripts/index_slope.py` (상세 JSON → 인덱스). 규칙 구현은 `scripts/build_data_split.py` 의 `kga_slope()` 한 곳.

---

## 3. courses/{id}.json — 12키 스키마 (`stage2c/1.0`)

```jsonc
{
  "course_id": "kr-golf-0002",
  "meta":      { name, schema, batch, has_detail, generated_at, normalized_at, coverage_metric },
  "master":    { 이름·주소·행정코드·좌표·전화·홈페이지·운영사·면적·개장·상태·클러스터·병합이력 },
  "course":    { holes, holes_received, course_names, membership_type, night_light, blocks,
                 grass{tee,fairway,green}, kga, kga_hole_est, extra_courses, hole_by_hole, length_m, par },
  "fee":       { weekday, weekend, weekday_text, weekend_text, basis, holes, tax_included, cart, caddie,
                 as_of, source_url, note, sources[], market, official_green, official_table,
                 official_detail, member, checked_at },
  "cancel":    { cancel_policy, open_cycle, notes, evidence[], weather_evidence[] },
  "ops":       { nocaddie, two_player, three_player, five_player, marshal_caddie, cart_type,
                 cart_entry, bagdrop, mat, checkin, locker, sauna, dress, pace },   // 각 { value, evidence[] }
  "facilities":{ practice, indoor_range, food, snack_bar, locker_sauna, lodging, other, night,
                 closed_days, shuttle, proshop, ev_charge, gf_facilities[] },       // 각 { value, evidence[] }
  "rental":    { available, full_set, fee_text, brand, left_handed, shoes, nine_hole, range_finder,
                 reservation, source_url, evidence[], official, nearby_delivery{…} },
  "briefing":  { notices{url, items[], tags}, review, fee_change, recent_notice_text, course_notes,
                 alert{level,summary,detail,period,confirmed,…}, unconfirmed[], sources[], collected_at },
  "collection":{ official_site, official_reason, pages_collected, third_party{teepick,greenfeeguide},
                 render_hint, plan_strategy, browser_pages, browser_pdf[] },
  "coverage":  { basic, course, fee, ops, facility, briefing, rental }   // 0~1 채움률
}
```

### master 의 주소·이용형태 구분 (v29.2, 2026-11-30)

모든 구장에 **도로명주소와 지번주소를 함께** 둔다. 한 시설에 회원제와 대중제가 함께 운영되면
`membership_sections` 로 구분해 적는다(주소·전화가 다르면 구분마다 다른 값을 쓴다).

```jsonc
"master": {
  "address":       "경상남도 김해시 인제로 495",          // 기존 필드(등록 주소) — 호환용으로 남긴다
  "address_road":  "경상남도 김해시 인제로 495",          // 도로명주소
  "address_lot":   "경상남도 김해시 삼방동 산 7-1",         // 지번주소
  "address_source": "카카오맵 주소검색(도로명↔지번 대조) · 2026-11-30",
  "address_checked_at": "2026-11-30",
  "address_flag":  "road_unassigned",                    // 도로명이 없을 때만(사업 예정지·산지)
  "mixed_membership": true,
  "membership_sections": [
    { "type": "회원제", "holes": 45, "address_road": "경상남도 김해시 인제로 502",
      "address_lot": "경상남도 김해시 삼방동 산 1-1", "tel": "055-337-0091", "separate": true },
    { "type": "대중제", "holes": 9, "address_road": "경상남도 김해시 인제로 495",
      "address_lot": "경상남도 김해시 삼방동 산 7-1", "tel": "055-337-8611", "separate": true }
  ]
}
```

| 필드 | 설명 |
| --- | --- |
| `address_road` | 도로명주소. **519곳**. 도로명주소가 부여되지 않은 21곳은 `null` + `address_flag: "road_unassigned"` — 미착공·건설중·취소 사업지 19곳과, 영업 중이지만 산지 필지라 도로명이 없는 2곳(보성에덴CC·광주 체력단련장) |
| `address_lot` | 지번주소. **540곳 모두** 값이 있다(부지가 정해지지 않은 1곳은 `일원` 표기 + `address_flag: "lot_area_only"`) |
| `address_source` / `address_checked_at` | 두 주소를 확인한 방법과 날짜. 일반 화면에는 띄우지 않고 관리자 모드에서만 보여 준다 |
| `membership_sections[].tel` | 구분마다 전화가 다른 구장만 값이 다르다(천룡CC·가야컨트리클럽·나인브릿지) |
| `membership_sections[].separate` | `true`면 예약·요금 창구가 구분별로 따로 있다 |

- **혼재 구장 30곳**: 홀 구성에 회원제·대중제(·비회원제)가 둘 이상 있는 구장. 구분·홀 수는 문화체육관광부
  「전국 골프장 현황」 등록값, 주소·전화는 구장 공개 자료로 확인했다.
- 같은 이름의 회원제·대중제가 **따로 등록된** 구장(벨라45 오너스/마스터스, 안성베네스트 회원제/일반대중홀,
  코리아CC/코리아퍼블릭GC)은 각각 별도 레코드로 두었다 — `membership_sections` 는 한 레코드 안에 두 구분이
  함께 등록된 경우에만 쓴다.
- EN/JP 화면은 `i18n.en|jp.master.address_road`·`address_lot`(과 `membership_sections[].address_*`)의
  로마자 표기를 쓴다(`scripts/romanize_ko.py`).
- 상세가 없는 25곳은 요약 화면에서도 주소가 보이도록 `index.courses[].address_road`·`address_lot` 을 쓴다.
- 갱신: `python3 scripts/apply_dual_address_2026_11_30.py` → `npm run data:build`
  (원본 표는 `data/source/dual_address_2026_11_30.json`, `data/source/membership_sections_2026_11_30.json`).

### cancel 의 파싱 보조값 (v29.1, 2026-11-28)

`cancel_policy`·`open_cycle` **원문은 그대로 둔 채** 계산용 값만 덧붙입니다(`scripts/parse_booking_rules.py`).
원문에서 기계적으로 읽지 못한 구장은 필드가 없고, 화면은 원문만 보여 줍니다.

```jsonc
"cancel": {
  "cancel_policy": "…원문…",
  "open_cycle": "…원문…",
  "parsed_cancel": {
    "free": { "weekday": { "days_before": 3, "time": "17:00" }, "weekend": { "days_before": 4 } },
    "penalty": [ { "day": "weekday|null", "from_days": 2, "to_days": 1, "pct": 10,
                   "suspend_months": null, "suspend_days": null, "text": "…" } ],
    "basis": "person|team|unknown",     // % 위약의 기준 금액
    "scope": "member|non_member|unknown",
    "confidence": "high|medium|low",
    "basis_text": ["…원문 발췌…"], "penalty_text": ["…"]
  },
  "parsed_open": {
    "rules": [ { "scope": "weekday|weekend|both", "unit": "week|day|month", "before": 4,
                 "weekday": "월", "time": "09:00", "member": null } ],
    "monthly": [ { "day": 1, "time": "09:00", "scope": "both" } ],
    "weekly": { "weekday": "월", "time": "09:00" },
    "method": "lottery|fcfs|online|phone|onsite|null",
    "recurring": false, "member_only": false, "ambiguous": false,
    "confidence": "high|medium|low", "text": "…"
  },
  "weather_summary": ["악천후 정산 규정에서 뽑은 짧은 문장(최대 2개)"]
}
```

- `parsed_cancel` 380곳(무료 마감 348 · high 99) · `parsed_open` 351곳(high 87) — 2026-11-28 기준, 나머지는 원문만.
- `time` 이 없으면 시각 미확인(화면은 "시간 미확인"). `confidence: low` 는 화면에서 "원문 확인 필요"로 표시합니다.
- **계산은 참고값입니다.** 회원/비회원·시즌별로 규정이 갈리는 구장이 있어 화면은 항상 "골프장 확인 권장"을 함께 표기합니다.

### alerts.json — 휴장·에어레이션·요금 변경

```jsonc
{ "dataset": { "built_at": "…", "count": 99, "with_period": 28 },
  "items": [ { "id": "kr-golf-0116", "name": "해비치 컨트리클럽", "sido": "경기", "sigungu": "여주시",
               "kind": "closure|aeration|fee_change|note|notice", "source": "alert|notice",
               "title": "동계휴장 확정 (2026.12.21~2027.02.25)",
               "from": "2026-12-21", "to": "2027-02-25", "reopen": null,
               "confirmed": true, "level": "closure", "url": "https://…", "updated": "2026-11-27" } ] }
```

- `source: alert` 는 상세의 `briefing.alert`(확인된 운영 알림), `source: notice` 는 공지 제목에서 기간을 읽은 항목입니다.
- 연도 없는 제목("12월 21일(월) 휴장")은 **요일이 맞는 해**를 골라 날짜를 정하고, 되풀이 규칙("매월 셋째 월요일")은 날짜를 만들지 않습니다.
- 기간을 읽지 못한 항목은 `from: null` 로 남기고 화면은 "일정 미상"으로 분리합니다.

### booking_rules.json — 목록·내 구장용 요약

`{ "dataset": {…}, "rules": { "kr-golf-0002": { "cancel": {…}, "open": {…} } } }`
— 상세 JSON 의 `parsed_cancel`·`parsed_open` 에서 **원문 발췌(text)를 뺀** 계산용 값만 담습니다(약 170KB).

### 값 표기 규칙 (가장 중요)

| 표기 | 의미 | 화면 처리 |
| --- | --- | --- |
| `null` / `[]` | **확인 안 됨** — 공개 정보에서 확인하지 못함 | 일반 화면은 행을 숨기고, 관리자 모드에서 `미확인`으로 표시. **"없음"으로 해석 금지** |
| `{ "value": …, "evidence": [...] }` | 확인된 값 + 원문 근거 | 값 표시, 근거는 접어서 제공 |
| `"value": "문구 확인(원문 근거)"` | 문구는 확인됐으나 정량화 불가 | 그대로 표시 |
| `"value": false` | 확인 결과 **불가/없음** | "불가"로 표시 |
| `browser:kr-golf-0002_fee-….pdf` | 수집 당시 아카이브 파일명(비공개) | 링크로 만들지 말 것 |
| `market.*` | 공시가가 아닌 관측 실거래 최저가 | "실거래 최저" 라벨 |

- 금액 단위: **원(KRW)**, 요금 기준: **1인 비회원**. 기준 홀수는 `fee.holes`(요약은 `green_fee.holes`)가 정한다 —
  필드가 없으면 18홀(표준 라운드), `null` 이면 요금표에 홀수 기준이 없어 확인하지 못한 값이다.
- 거리: km, 면적: ㎡, 길이: m·yd(필드별 표기)
- 좌표: WGS84, 시간대: Asia/Seoul
- `coverage` 는 7개 영역별 채움률입니다. 낮은 값은 "정보가 없다"는 뜻이며, 그 자체로 유용한 신호입니다.
  `npm run data:build` 가 현재 필드 값에서 매번 다시 계산합니다(`scripts/coverage_metric.py`, 정의는 `dataset.coverage_metric`).
  값은 `{name, distance_km}`·`{items}`·`{providers}` 처럼 구조로 담긴 값도 내용이 있으면 채워진 것으로 세고, 출처·확인일만 있는 항목은 비어 있는 것으로 봅니다.

---

## 4. status enum 처리 규칙

| status | 라벨 | 2026-11-26 기준 | 화면 규칙 |
| --- | --- | --- | --- |
| `operating` | 영업중 | 512곳 | 기본 노출. 요금·예약 안내 표시 |
| `suspended` | **휴업(영업중단)** | **1곳 — 아벨CC(`kr-golf-0511`)** | 배지로 구분. 목록 기본 필터에서 제외. 요금은 "마지막 확인값"으로만 표시 |
| `closed` | 폐업 | 2곳 — 코스모스링스CC(`0031`), ㈜그랜드부민 꿈드림목장(`0400`) | 명시적 폐업 배지. 예약·요금 UI 비활성 |
| `under_construction` | 건설중 | 5곳 — 골드힐CC, 테라CC, 김해 진례, 부안 격포, 홍성 서부 | `expected_open` 표시 |
| `planned` | 미착공 | 19곳 | `expected_open`·`project_stage` 표시 |
| `cancelled` | 사업 취소 | 1곳(대전 금고동) | `status_note`에 백지화 근거 표시 |

**`suspended`(아벨CC) 처리 원칙**
- 2025-07 영업중단(기업회생) → 2025-12 와이제이 인수 → 2026-05-07 회생절차 종결. 2026-11-26 기준 재개장 공지·티타임 판매가 확인되지 않아 `suspended`로 둡니다.
- 과거 명칭 `칼레이트CC`는 `aliases`에 남아 있으므로 검색으로 도달할 수 있어야 합니다.
- 재개장이 확인되면 `operating`으로 바꾸고 `status_note`에 근거를 남깁니다. **임의로 영업중 처리하지 마세요.**
- `closed` 와 달리 `suspended` 는 "언제든 재개 가능"을 전제로 데이터를 지우지 않고 유지합니다.

---

## 5. 시설 클러스터 (`clusters.json`, `index.courses[].cluster`)

같은 부지에 있으나 **등록·요금·예약 창구가 분리된** 코스를 하나의 시설로 묶는 식별자입니다(28개, 60개 코스).

- 목록 화면: 클러스터 구성원을 **한 항목으로 묶고** 시설명 + **구성원 홀수 합계**를 표기합니다.
- 상세 화면: 각 코스는 별도 레코드로 존재하며, 상세 상단에 "같은 부지 시설 N개 코스" 안내와 구성원 링크를 노출합니다.
- **ID를 합치지 않습니다.** 그린피·예약·취소 규정이 다를 수 있으므로 데이터는 분리 유지합니다.

### F020 — 익산컨트리클럽 + 상떼힐CC (표준 예시)

```json
{
  "id": "F020",
  "name": "익산컨트리클럽",
  "members": ["익산컨트리클럽", "상떼힐CC"],
  "basis": "동일 소재지(전북 익산시 무왕로38길 111)·동일 사업자(익산관광개발㈜)",
  "relationship": "익산컨트리클럽 정규 18홀(동·서코스) + 같은 부지 부속 퍼블릭 6홀(문체부 등록명 상떼힐CC). 클럽 전체가 2004~2019년 상떼힐익산컨트리클럽이었고, 2019년 익산컨트리클럽으로 환원. 24홀 960,591㎡ 한 부지이나 그린피·예약은 18홀/6홀 분리 운영."
}
```

| 레코드 | 이름 | 홀수 | 화면 표기 |
| --- | --- | --- | --- |
| `kr-golf-0498` | 익산컨트리클럽 | 18 | 목록에서 대표. **"익산컨트리클럽 (24홀)"** 로 합산 표기 |
| `kr-golf-0496` | 상떼힐CC | 6 | 상세에서 "같은 부지 6홀 · 예약·요금 별도" 로 연결 |

- 목록 카드 제목: `익산컨트리클럽 (24홀)`, 부제: `익산컨트리클럽 18홀 + 상떼힐CC 6홀`
- 상세: 18홀과 6홀의 **그린피·예약 창구가 별도**임을 명시. 24홀로 한 번에 예약된다고 안내하면 안 됩니다.
- 같은 방식이 적용되는 다른 예: 오시아노골프클럽+파인비치골프링크스(위탁 운영, 27홀로 통합 판매), 센추리21(3개 코스), 용평리조트, 클럽72, 설해원 등.

클러스터를 쓰지 않는 소비자는 `cluster` 가 `null` 인 구장만 개별 항목으로 취급하면 됩니다.

---

## 6. 렌탈·딜리버리 (`rental_providers.json`)

해외 골퍼·장비 없는 라운드를 위한 클럽 렌탈 업체 8곳입니다. 구장별 `rental.nearby_delivery.providers` 는 **그 구장이 속한 권역에 배송 가능한 업체**만 담고 있습니다.

| 필드 | 설명 |
| --- | --- |
| `id`, `name`, `phone`, `url` | 업체 식별자·명칭·공개 연락처·홈페이지 |
| `regions` | 서비스 권역(`수도권` `강원` `충청` `호남` `영남` `제주`) |
| `coverage` | `{ 권역: "O" \| "조건부" \| "X" \| "미확인" }` — `조건부`는 조건이 붙어 가능 |
| `price` | 대표 요금(업체 공개 기준) |
| `brands` | 취급 클럽 브랜드(좌타·여성 보유 여부 포함) |
| `delivery` | 배송·픽업 방식 |
| `languages` | 상담·예약 지원 언어 |
| `status` | 영업 상태(예: 아피오즈는 2026-11 기준 예약 중단) |
| `course_count` | 이 업체가 권역 매핑된 구장 수 |

- 공항 터미널 내 상주 렌탈 데스크는 사실상 없습니다.
- 재고·개별 견적·실제 배송 가능 여부는 전화·카카오톡 상담으로만 확인됩니다(데이터에 `미확인`으로 남김).
- 업체 연락처는 **업체가 공개한 사업자 번호**만 수록했습니다.

---

## 7. 그린피 스냅샷 (`price_history.json`, L2)

```jsonc
{
  "dataset": {
    "schema": "coursebrief/price-history-1",
    "created_at": "2026-11-28",
    "updated_at": "2026-11-28",
    "rule": "value-change-only",
    "counts": { "courses": 487, "records": 487 }
  },
  "courses": {
    "kr-golf-0001": [
      { "date": "2026-11-28", "weekday": 120000, "weekend": 190000, "cart": 100000, "caddie": 100000, "basis": "market" }
    ]
  }
}
```

- 기록 단위: 구장 · 날짜별 한 줄. 값은 `index.json` 의 `green_fee` + `cart` + `caddie` 를 그대로 옮긴 스냅샷입니다.
- **값이 바뀐 날만** 남깁니다. 같은 값이 이어지는 기간은 직전 기록값이 유지된 것으로 봅니다. 그래서 파일은 하루 수십 줄만 늘고, 화면은 기록된 시점의 값을 정확히 잇습니다.
- 한 구장에 같은 날짜 기록은 다시 쓰지 않습니다(멱등). 요금 값이 아직 없는 구장(53곳)은 기록하지 않습니다.
- 갱신: `npm run data:snapshot` (`scripts/record_price_snapshot.py`, `--date`/`--dry-run` 지원).
- 화면: 상세 `01 요금 · 예약` 의 `그린피 추이`. 기록이 **2회 이상**이면 SVG 선그래프, 1회뿐이면 그래프 대신 "첫 스냅샷 · 일일 업데이트로 추이 누적 예정"을 적습니다(없는 곡선을 그리지 않습니다).

---

## 8. 일일 날씨 이력 (`weather_history/YYYY-MM.json`, L3)

```jsonc
{
  "dataset": {
    "schema": "coursebrief/weather-history-1",
    "created_at": "2026-11-28",
    "updated_at": "2026-11-29T12:35:37+09:00",
    "source": { "api": "open-meteo.com/v1/forecast", "request": "timezone=Asia/Seoul&past_days=2&forecast_days=1" },
    "rule": "observed-wins",
    "units": { "temp_max": "°C", "precip_mm": "mm (그날 누적)", "…": "…" },
    "counts": { "days": 2, "courses": 539, "records": 1078, "by_day": { "2026-11-28": 539, "2026-11-29": 539 } }
  },
  "days": {
    "2026-11-28": {
      "kr-golf-0001": { "weather_code": 3, "temp_max": 8.1, "temp_min": 1.3, "precip_mm": 0.0,
                        "precip_prob_max": 4, "wind_max_kmh": 22.5,
                        "sunrise": "07:25", "sunset": "17:15", "kind": "observed" }
    },
    "2026-11-29": { "kr-golf-0001": { "…": "…", "kind": "forecast" } }
  }
}
```

- 단위: 날짜 → 구장 `id` → 그날 값. **`price_history.json`·`market_price_history` 와 `id` · 날짜로 그대로 조인**합니다.
- 그날의 지난 날짜는 **관측·재분석 확정치(`kind: "observed"`)**, 당일은 **예보치(`kind: "forecast"`)** 입니다. 어제 남긴 예보치는 다음 실행에서 확정치로 바뀝니다.
- 이미 `observed` 인 칸은 덮어쓰지 않습니다(멱등). 같은 날 다시 돌리면 오늘의 예보만 새 값으로 갱신됩니다.
- 좌표가 있는 구장 전부(**539곳**)를 남깁니다. 좌표가 없는 1곳(미착공)은 빠집니다.
- 출처: Open-Meteo 무료 Forecast API(비상업 이용 조건). 50곳씩 묶어 호출하고 429·5xx 는 지수 백오프로 재시도합니다.
- 값이 없는 항목은 `null` 입니다.
- 갱신: `npm run data:weather` (`scripts/record_weather_snapshot.py`, `--date`/`--dry-run`/`--batch-size` 지원).
- 배포본(`dist/`)에는 복사하지 않습니다(사이트가 쓰지 않는 분석용 이력).

---

## 9. 일일 관측최저가 이력 (`market_price_history/YYYY-MM.json`, L3)

```jsonc
{
  "dataset": {
    "schema": "coursebrief/market-price-history-1",
    "created_at": "2026-11-29",
    "updated_at": "2026-11-29T12:38:37+09:00",
    "counts": { "days": 1, "courses": 278, "records": 278, "by_day": { "2026-11-29": 278 } }
  },
  "days": {
    "2026-11-29": {
      "kr-golf-0001": { "weekday": 120000, "weekend": 190000,
                        "source": "티픽골프장(실거래 관측)", "checked_at": "2026-11-27" }
    }
  }
}
```

- 값은 상세 `fee.market` 의 실거래 관측 최저가(`weekday_min` → `weekday`, `weekend_min` → `weekend`)입니다. 상세 `fee` 에 `market` 키가 있는데 값이 비어 있으면(명시적 `null` 포함) 상세가 우선이므로 `index.json` 폴백을 타지 않습니다. `fee.market` 키 자체가 없을 때만 `fee.weekday_basis`/`weekend_basis` 가 `market` 인 요금, 그것도 없으면 `index.json` 의 `green_fee.basis == "market"` 값을 시드로 씁니다.
- **같은 날 재실행** 시 이번 스냅샷에 없는 구장(관측값이 비워진 구장)은 그날 기록에서 삭제합니다(`removed` 로 집계).
- **값이 바뀌지 않아도 매일 남깁니다** — 날씨와 날짜로 맞물려 봐야 하므로 `price_history.json`(값이 바뀐 날만)과 규칙이 다릅니다.
- 그날 관측최저가가 없는 구장은 그날 기록하지 않습니다(2026-11-29 기준 278곳).
- 갱신: `npm run data:market` (`scripts/record_market_snapshot.py`, `--date`/`--dry-run` 지원). 배포본에는 복사하지 않습니다.
- **정정(제외) 목록**: 같은 폴더의 `corrections.json` (schema `coursebrief/market-history-corrections-1`)에 예약처 오귀속 등으로 판명돼 뺀 (구장·날짜) 기록을 사유·PR와 함께 적어 둡니다. `npm run verify` 가 이 기록이 이력에 다시 생기지 않았는지, 최신일 기록이 현재 상세 `fee.market`(값·출처·확인일)과 1:1 인지, `counts` 와 값 형식이 맞는지 검사합니다.

---

## 10. 검색

### 정적 검색 (기본, 0원)

`web/assets/search.ts` 의 `LocalSearchAdapter` 가 브라우저에서 인덱스를 검색합니다(타입 계약: `shared/types/search.ts`).

- 한글 **초성 검색**(`ㅇㅅ` → 익산, 인서울…), 부분 일치, 공백 분리 다중 토큰 AND
- 필드 가중치: 이름 일치 > 이름 접두 > 이름 포함 > 이명 > 초성 > 시군구 > 시도 > 이용형태 > ID
- 필터(지역·상태·이용형태·홀수·그린피)는 검색 결과 위에 별도 적용

### Elasticsearch (선택)

`elasticsearch/` 에 nori 한국어 분석기 기준 매핑, bulk NDJSON 생성·적재 스크립트, `docker-compose.yml`, ES 어댑터(`EsSearchAdapter`)가 있습니다. `shared/types/search.ts` 의 `SearchAdapter` 계약만 같으면 교체할 수 있습니다.

```js
// 교체 방법 (index.html 앞에 설정 추가)
window.COURSEBRIEF_CONFIG = { search: { mode: "es", endpoint: "/api/search" } };
```

ES 가 응답하지 않으면 자동으로 정적 검색으로 되돌아갑니다. 자세한 절차는 `elasticsearch/README.md`.

---

## 11. 갱신·검증

```bash
npm run data:build   # data/source/golf_courses_all_v29.json → data/v29/* 재생성
npm run data:check   # 12키 무결성·개수·금지 문자열·인덱스 300KB 이하 검증
npm run data:snapshot # 그린피 스냅샷(price_history.json, 값이 바뀐 날만)
npm run data:weather # 일일 날씨 이력(어제 관측 + 오늘 예보, 539곳)
npm run data:market  # 일일 관측최저가 이력(날씨와 같은 날짜·구장 키)
npm run typecheck    # TypeScript(웹·Pages Functions) 타입 검사
npm run build        # typecheck 후 dist/ 생성 (웹 번들 + 데이터)
npm run verify       # 빌드 산출물 검증
```

갱신 주기 권고: 요금·공지는 **월 1회**, 상태(폐업·개칭)는 **분기 1회**, KGA 레이팅은 **반기 1회**.

## 12. 한계

- 문체부 원본은 2024-12-31 기준이라 신규·폐업 골프장이 반영되지 않을 수 있습니다(상태는 별도 조사로 보정).
- KGA 레이팅은 회원사 중심 276개 골프장만 존재하며, 9홀 단독 코스는 "핸디캡 산정 불가"로 등록된 경우가 있습니다.
- 공지 본문이 이미지인 골프장이 많아 제목·날짜만 수집된 경우가 있습니다.
- 좌표 정밀도는 `master.geo_confidence`(high/medium/low)로 구분되며, 건설 예정지는 주소 지오코딩 오차가 있습니다.

## 13. 공개 배포 처리

이 저장소는 공개 저장소입니다. 분할 과정에서 다음을 제거·치환했습니다.

- 내부 작업 경로(`memory/…`, `clones/…`) → 파일명만 남김
- 협업자 실명이 들어간 출처 표기 → `외부 데이터 검수` / `외부 데이터 수신`
- 개인 계정 정보(이메일·개인 전화번호) 없음. 수록된 연락처는 **골프장·업체가 공개한 사업자 번호**뿐입니다.
