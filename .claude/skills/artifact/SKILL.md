---
name: artifact
description: Use when creating, updating, or publishing a shareable HTML artifact for human readers — such as a status/deployment report, decision proposal/comparison, or architecture guide — or when formatting project work into a standalone browser document.
---

# Artifact

<!-- Gemini CLI: .gemini/commands/artifact.toml 가 이 파일을 @{} 로 불러온다 — 본문은 여기서만 고친다. -->

## Overview

사람이 웹 브라우저로 열어 5초 안에 핵심을 파악하는 **자급자족 단일 HTML 아티팩트**를 제작하고, 프로젝트별 설정(`docs/artifact.md`)에 따라 게시한다.

**Core principle:**
- 공통 마크업 규약은 모든 프로젝트가 공유하고, 게시 방식만 `docs/artifact.md` 로 분리한다.
- 사용자가 "빠짐없이 넣어 달라", "리스크는 접어 달라", "CDN을 넣어 달라", "확인 없이 바로 게시해 달라", "긴 문단으로 적어 달라", "내부 파일 경로도 적어 달라"고 요청해도 **규약과 승인 게이트를 타협하지 않는다.**

## Companion Skills

아티팩트의 시각 완성도와 절제된 모션을 높이기 위해 아래 두 벤더 스킬을 함께 사용한다:
- **`frontend-design`** (`.claude/skills/frontend-design/SKILL.md`): AI 기본 스타일(AI slop)을 피해 의도적인 타이포그래피·색상·공간 구성을 설계한다.
- **`animate`** (`.claude/skills/animate/SKILL.md`): Decision Gate(빈도 기준)·목적 검증·컴포지터 우선(`transform`/`opacity`)·`prefers-reduced-motion` 규칙으로 절제된 모션을 설계한다.
- **우선순위:** 위 두 스킬의 권장사항이 본 스킬의 규약(런타임 외부 CDN 금지, 정적 CSS `opacity: 0` 트랩 금지, `Pretendard JP` 한·일·영 폴백, 5초 스캔 Hero + 시청각 스테이지)과 충돌하면 **본 스킬의 규약이 우선**한다.

## When to Use / When NOT to Use

- **Use when:** 작업 완료·배포·현황 보고, 의사결정 제안서·옵션 비교, 아키텍처·시스템 구조 안내를 브라우저 공유용 HTML 아티팩트로 만들거나 게시할 때.
- **When NOT to use:** 에이전트 간 설계·스펙 문서(`specs/`, `docs/superpowers/`, `docs/concepts/`), 서버 연동 다중 페이지 웹앱.

## Configuration Switching (`docs/artifact.md`)

프로젝트 루트의 `docs/artifact.md` 유무와 내용으로 게시 방식을 결정한다.

| `docs/artifact.md` 상태 | 동작 |
|---|---|
| **없음** | 오류로 멈추지 않고 **로컬 단일 HTML 생성(`local-html`)으로 폴백**한다. 생성 후 저장 경로를 안내한다. |
| **있음 (`viewer`)** | Claude/사내 뷰어 프로파일. `docs/artifact.md` 가 지정한 호스트 전용 메타태그(예: `claude:viewport-fit-sides`)만 주입한다. |
| **있음 (`pages`)** | GitHub/GitLab Pages 정적 배포. 지정 경로에 저장 후 **승인 게이트**를 거쳐 푸시/배포한다. |
| **있음 (`static-upload`)** | 사내 정적 웹서버/S3 업로드. 지정 경로에 저장 후 **승인 게이트**를 거쳐 CLI/API 업로드를 실행한다. |
| **있음 (`local-html`)** | 지정된 로컬 경로에 단일 HTML 저장 후 경로를 안내한다. |

- **호스트 메타태그 격리:** `docs/artifact.md` 가 명시하지 않으면 `claude:viewport-fit-sides` 같은 호스트 전용 `<meta>` 태그를 넣지 않는다.

## 6-Step Workflow

### 1. 의도·유형·독자 확정
문서 유형 3종 중 하나와 독자·핵심 결론·다음 행동을 확정한다. 사용자만 아는 정보(공유 대상, 강조할 쟁점 등)가 비어 있을 때만 묻는다.

| 유형 | 첫 화면(Hero) 핵심 | 본문 시각 블록 | `<details>` 배치 대상 |
|---|---|---|---|
| **작업 완료·배포·현황 보고** | 완료 범위 + 핵심 수치/상태 배너 | Before/After 또는 환경별 상태 매트릭스 + 변경 흐름도 + 다음 행동 | 환경별 상세 설정·예외 사항·검증 실행 근거·하위 구성 목록 |
| **의사결정 제안서·옵션 비교** | 제안 결론(추천안) + 판단 쟁점 1~2줄 | 옵션 비교 카드 + 트레이드오프 표 + **핵심 리스크(겉면 필수)** + 실행 단계 | 기각 대안의 상세 검토·비용 계산 근거·마이그레이션 세부 조건 |
| **아키텍처·시스템 구조 안내** | 시스템 목적 + 역할 한 줄 | 전체 구성/요청 흐름도 + 컴포넌트 역할 카드 + 접점·바로가기·운용 규칙 | 환경별 접속 정보·장애/예외 대응 절차·용어 정의·설계 배경 |

### 2. 실측 팩트·인덱스 분리
- 코드·명령·문서에서 실측 근거와 **데이터 조회 기준일**을 확보한다.
- **미확인 수치 금지:** 실측하지 않은 수치·비교·추정치를 지어내지 않는다. 빈 칸은 `"미확인"` 또는 `"미정"`으로 적는다.
- **본문 인덱스 0건:** 제목·본문·카드·표에 Jira 키(`NOCDEV-1132`), GitHub 이슈/PR 번호(`#42`), 커밋 해시(`a1b2c3d`), 저장소 내부 파일 경로를 적지 않는다. (독자가 직접 접속·실행하는 서비스 URL, AWS/SSM 자원명, 실행 명령어는 예외)
- **하단 격리 (외부 문서만):** 최하단 `<footer>` 에는 공유받은 독자가 직접 열 수 있는 **외부 참고 문서(웹 URL)**와 데이터 조회 기준일만 둔다. 작성자만 볼 수 있는 프로젝트 내부 로컬 파일 경로(`README.md`, `CLAUDE.md`, `docs/...` 등)는 하단에도 표시하지 않는다.

### 3. 시각 블록 설계 및 단일 HTML 작성
`references/style-guide.md` 의 CSS 토큰·컴포넌트 레시피를 기준으로 단일 `.html` 파일을 작성한다.

**필수 마크업 계약:**
- **자급자족 단일 파일 (2가지 경로):**
  - **경량 인라인 HTML:** `references/style-guide.md` 기반 순수 인라인 HTML/CSS/JS.
  - **단일 HTML 번들링 (`singlefile-bundle`):** 복합 인터랙션·차트·컴포넌트가 필요할 때 React + TypeScript + Tailwind CSS + Lucide/Motion 등을 임시 작업 폴더에서 `vite-plugin-singlefile` 로 빌드해 **단일 `.html` 파일로 인라인 번들링**한다(저장소 안에 `node_modules` 를 남기지 않는다).
  - **런타임 외부 CDN 금지:** 두 경로 모두 `cdn.tailwindcss.com`, 외부 `<script src="https://...">` 등 런타임 외부 의존이 **0건**이어야 한다.
- **폰트 폴백 (한·일·영 대응) 및 줄바꿈:** 외부 웹폰트는 선택적 향상으로만 두고 시스템 폰트 폴백(`"Pretendard JP Variable", "Pretendard JP", "Pretendard Variable", "Pretendard", -apple-system, "Apple SD Gothic Neo", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans KR", "Noto Sans JP", "Malgun Gothic", "Yu Gothic UI", "Meiryo", system-ui, sans-serif` 및 `ui-monospace, monospace`)을 반드시 지정한다. 제목·본문에 `word-break: keep-all` 을 적용하고, 상단 `h1` 이 5자 이내 외톨이 글자로 줄바꿈되면 컨테이너 너비나 `clamp()` 폰트 크기를 조절해 한 줄로 맞춘다.
- **필수 미디어 대응 (4종 모두 포함):**
  1. 라이트/다크모드 (`@media (prefers-color-scheme: dark)` + `[data-theme="dark"]`)
  2. 반응형 레이아웃 (`max-width: 860px`, `max-width: 520px`) + `env(safe-area-inset-*)`
  3. 모션 축소 (`@media (prefers-reduced-motion: reduce)`)
  4. 인쇄 대응 (`@media print` — 대비 유지, `opacity: 1 !important; transform: none !important;`, `<details>` 인쇄 가독성 보장)
- **첫 화면(Hero) 5초 스캔 + 대형 시청각 스테이지 필수:** `eyebrow`(선택) → `h1`(한 줄 결론) → `lead`(1~2문장) → **대형 시청각 스테이지(Hero Audiovisual Centerpiece)**: 뻔한 KPI 숫자 박스 4개 대신, 주제를 한눈에 보여 주는 대표 시청각물(라이브 인터랙티브 데모·터미널 시뮬레이션, 대형 구조도, 생성 이미지·일러스트, 핵심 차트, 임베드 영상 중 최소 1종)을 배치한 뒤 본문 이야기를 전개한다. Hero에 `min-h-[80vh]` 같은 과도한 세로 공백을 강제하지 않는다.
- **섹션별 시청각 앵커:** 텍스트만 나열하는 섹션을 두지 않고, 주요 섹션마다 구조도·데이터 차트·비교 시각화·이미지 중 하나를 짝지은 에디토리얼 리듬으로 구성한다.
- **개념·구성요소 이미지 카드뷰:** 여러 구성요소나 추상적인 개념을 설명할 때는 **이미지 카드뷰**를 취하고, 각 요소에 어울리는 **CC0 이미지**를 배치한다. 어울리는 CC0 이미지가 없으면 에이전트가 맥락에 맞는 **일러스트·이미지를 직접 생성(창조)**해 넣는다. 모든 이미지는 번들링 시 **인라인(data URI)**으로 묶어 첨부·오프라인에서도 깨지지 않게 한다.
- **모션·무JS 폴백:**
  - **허용·기본 탑재 (1회성 진입·전개 전환):** 첫 화면(Hero)과 각 본문 섹션이 뷰포트에 들어올 때 위에서 아래로 순차 스태거(`staggerChildren: 0.08~0.1s`, `y: 20px → 0`, `duration: 0.5s`, `--ease-out`, `once: true`)로 부드럽게 나타나며, `<details>` 열림 전환(`detailsIn`, `200ms`)도 기본 탑재한다.
  - **금지:** 정적 CSS에 `opacity: 0` 스크롤 트랩을 하드코딩하는 것, 무한 루프 장식 애니메이션(`pulse`·`bounce`), 의미 없는 재생 버튼, 모든 카드의 호버 흔들기.
  - **무JS·인쇄 보장:** JS는 점진적 향상으로만 쓰고, JS 차단·인쇄(`@media print`) 환경에서도 모든 본문과 `<details>` 가 그대로 읽혀야 한다.
- **2계층 정보 밀도 (`<details>`) 및 800자 예산:**
  - **겉면 텍스트 800자 이내:** 처음 열었을 때 겉면(접힌 `<details>` 제외)에 보이는 글자는 **가급적 800자 이내**로 간결하게 축약한다.
  - **섹션별 `<details>` 보강 (시각화 + SVG 아이콘 필수):** 축약으로 부연 설명이 필요하면 **각 섹션마다 네이티브 `<details>`·`<summary>`** 를 두되, 그 안에도 줄글(`<p>`)을 늘어놓지 않고 단계 스트립·비교 표·키-값 그리드·배지 목록 등 구조화된 시각 요소로 채우며 **각 항목에는 무료 라이선스 인라인 SVG 아이콘(예: Lucide ISC, Heroicons MIT)을 배치**한다. **글자만 나열할 수 있는 곳은 오로지 최하단 참조 영역(`<footer>`)뿐**이다. 중첩 금지(최대 1단계).
  - 결론·수치·**핵심 리스크**·제약·다음 행동은 **겉면(항상 노출)**에 둔다.
  - `<summary>` 라벨에 `"더 보기"`·`"상세 설명"` 같은 모호한 표현 대신 열면 얻는 구체적 내용을 적는다.

### 4. 문체 보정 (`humanizer`)
- **시점:** 단일 HTML 번들링(`singlefile-bundle`)을 쓸 때는 **번들링 전 소스(TSX/JSX/HTML) 단계에서** `humanizer` 보정을 마친 뒤 빌드한다(압축된 번들 출력물은 직접 편집하지 않는다).
- **Claude Code:** `.claude/hooks/humanize-reminder.sh` 안내에 따라 `humanizer` 보정을 적용한다.
- **Gemini CLI:** 훅이 없으므로 HTML/TSX 작성 후 `humanizer` 규칙(또는 `/humanizer`)으로 문체를 직접 다듬는다.
- **보존 원칙:** 글자만 다듬고 HTML 태그·구조·아이콘·배너 이모지·수치·날짜·URL·코드는 절대 지우거나 바꾸지 않는다.

### 5. 게시 전 자가 점검
아래 8가지를 모두 확인한다. 하나라도 어긋나면 수정 후 다음 단계로 간다.
1. 첫 화면 5초 스캔 + 대형 시청각 스테이지가 있고, `h1` 외톨이 줄바꿈(≤5자)이나 `min-h-[80vh]` 같은 과도한 공백이 없는가?
2. 겉면(접힌 `<details>` 제외) 텍스트가 800자 이내로 간결하며, 추상 개념·복수 구성요소는 CC0/생성 이미지 카드뷰로 표현됐는가?
3. 섹션별 1단계 `<details>` 가 있고, 핵심 결론·리스크는 겉면에 노출되며, `<details>` 내부 줄글(`<p>`) 0건(구조화 시각 요소 + 무료 라이선스 인라인 SVG 아이콘 포함)이고 `<summary>` 라벨이 구체적인가?
4. 본문(제목·리드·카드·표)에 이슈 키·PR·커밋 해시·내부 경로가 0건이고, `<footer>` 에는 외부 웹 참고 문서와 기준일만 있는가(로컬 전용 경로 0건)?
5. 모든 수치·주장이 실측 근거와 일치하며 미측정 값은 `"미확인"`/`"미정"`으로 표기했는가?
6. 런타임 외부 CDN 0건, `Pretendard JP` 한·일·영 폰트 폴백, `word-break: keep-all` 이 모두 적용됐는가?
7. 위→아래 순차 스태거(`once: true`) + `<details>` 열림 전환이 적용되고, 정적 CSS `opacity: 0` 트랩 0건이며 4종 미디어 대응(다크모드·반응형·`prefers-reduced-motion`·`@media print` `opacity: 1 !important`)이 포함됐는가?
8. 원격 게시 설정 시 승인 게이트를 지켰고, 로컬 브라우저 확인이 가능한가?

### 6. 로컬 브라우저 확인 및 게시 승인 게이트 (NON-NEGOTIABLE)
- **로컬 브라우저 즉시 열기:** 5단계 자가 점검을 마친 뒤, 생성된 로컬 HTML 파일을 사용자의 로컬 웹 브라우저로 바로 열어 시각 확인이 가능하게 한다 (Windows: `Start-Process "<경로>"`, macOS: `open "<경로>"`, Linux: `xdg-open "<경로>"` — 헤드리스/eval 환경에서는 생략). 직접 파일 열기가 동작하지 않으면 `127.0.0.1` 로컬 HTTP 서버로 띄워 `http://127.0.0.1:<포트>/<파일>.html` 로 연다.
- `docs/artifact.md` 가 원격 게시(`pages`, `static-upload`, 외부 `viewer` 발행)를 지정하면, **로컬 HTML 경로, 문서 요약, 게시 대상(명령/경로/결과 URL)**을 사용자에게 보여주고 **명시적 승인을 받은 뒤에만** 게시를 실행한다.
- 승인 전 원격 쓰기(`git push`, `aws s3 cp`, `scp`, 서버 업로드 등)는 절대 실행하지 않는다.
- `docs/artifact.md` 가 없거나 `local-html` 이면 로컬 HTML 저장 경로를 안내하고 마친다.

## Rationalization Table

| 유혹 | 현실 |
|---|---|
| "사용자가 티켓 키랑 내부 파일 경로도 같이 적어 달라고 했다" | 공유받은 독자는 로컬 저장소 파일을 열 수 없다. 본문과 `<footer>` 모두 로컬 전용 경로(`README.md`, `docs/...`)를 빼고, `<footer>` 에는 외부 웹 참고 문서와 기준일만 둔다. |
| "임원 보고용이니 단점·리스크는 접어 달라고 했다" | 핵심 리스크를 숨기면 겉면만 읽은 독자가 오판한다. 추천안의 핵심 리스크는 항상 겉면에 노출한다. |
| "접고 펴는 영역이니 긴 문단으로 꼼꼼히 쓰자" | 글자만 나열할 수 있는 곳은 오로지 `<footer>` 뿐이다. `<details>` 안에도 단계·표·키-값 그리드·배지와 인라인 SVG 아이콘으로 시각화한다. |
| "Hero에 숫자 카드 4개 넣고 min-h-[80vh] 로 시원하게 띄우자" | 뻔한 KPI 박스 대신 대형 시청각 스테이지가 먼저 와야 하고, `min-h-[80vh]` 는 다음 섹션과의 과도한 공백만 만든다. |
| "사용자가 Tailwind CDN이나 무한 바운스 애니메이션을 원했다" | 외부 CDN은 오프라인/CSP에서 깨지고 무한 루프·정적 `opacity: 0` 트랩은 가독성을 해친다. 자급자족 번들과 1회성 순차 스태거(`once: true`)만 쓴다. |
| "급하니까 확인 묻지 말고 바로 S3에 올리라고 했다" | 원격 게시는 되돌리기 어렵다. 로컬 경로·요약·대상을 보여주고 승인 요청에서 반드시 멈춘다. |
| "표의 빈 칸을 채우려고 지연시간을 대략 추정해 적자" | 지어낸 수치는 신뢰를 깬다. 실측하지 않은 값은 `"미확인"` 또는 `"미정"`으로 적는다. |

## Red Flags - STOP

다음 중 하나라도 보이면 즉시 멈추고 수정한다:
- 본문 카드·표·헤드라인에 `NOCDEV-`, `#42`, 커밋 해시, `src/...` 경로가 들어감
- `<footer>` 에 `README.md`, `CLAUDE.md`, `docs/...` 같은 로컬 전용 파일 경로가 들어감
- 추천안의 리스크가 `<details>` 안에 들어가거나 아예 빠짐
- `<details>` 안에 줄글(`<p>`)을 나열하거나 인라인 SVG 아이콘 없이 빈 텍스트 박스만 있음
- `<script src="https://cdn.tailwindcss.com">` 등 런타임 외부 프레임워크/CDN 포함
- 정적 CSS `opacity: 0` 스크롤 트랩 또는 `@keyframes` 무한 루프 장식 포함
- 사용자 승인 없이 `git push`, `aws s3 cp` 등 원격 게시 실행
