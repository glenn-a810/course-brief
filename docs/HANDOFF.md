# HANDOFF — course-brief

## 만든 것

- CourseBrief (코스브리프) — 전국 540개 골프장의 코스 스펙·그린피·예약 규칙·현장 운영 디테일·부대시설·최근 공지·클럽 렌탈을 7개 영역으로 정리한 골프장 실전 브리핑 서비스
- 정적 웹(Cloudflare Pages) + React Native 앱이 같은 JSON 데이터를 사용한다. 데이터: `data/v29/` (540곳 경량 인덱스 + 구장별 상세 540개 JSON, 타입 `shared/types/`)
- 스택: TypeScript 소스 → esbuild 번들 (런타임 의존성 0의 정적 사이트 `dist/`), Python 데이터 파이프라인 (`scripts/*.py` — 데이터 빌드·패치·스냅샷), Elasticsearch(nori) 어댑터 선택 장착
- 검색(한글 초성·부분일치·다중 필터), 지도 뷰(Leaflet + OpenStreetMap), 총비용 계산기, 라운드 플래너, 휴장·정비 캘린더, 관심 골프장

## 검증된 것 (명령어 + 결과)

(미작성 — 첫 인계 때 채운다)

## 다음 할 일

(미작성)

## 알려진 문제

(미작성)

## 명령어

- `npm run build` — typecheck + check:i18n + `node scripts/build-site.mjs`
- `npm run verify` — `node scripts/verify.mjs`
- `npm run check` — build + verify
- `npm run preview` — `node scripts/serve.mjs`
- `npm run typecheck`
- `npm run data:build` / `data:check` / `data:rules` / `data:slope` / `data:snapshot` / `data:weather` / `data:market` — Python 데이터 파이프라인
- `npm run es:up` / `es:down` / `es:bulk` — Elasticsearch

## 결정 사항

(미작성)
