# AGENTS.md — course-brief

CourseBrief (코스브리프) — 전국 540개 골프장 실전 브리핑 서비스. TypeScript 정적 웹(esbuild) + Python 데이터 파이프라인 + Elasticsearch 어댑터 선택. 정적 웹(Cloudflare Pages)과 React Native 앱이 `data/v29/` JSON 데이터를 공유한다.

## 워크플로

- `CLAUDE.md`는 이 저장소의 AI 작업 규칙이다.
- `docs/agents.md`는 멀티 에이전트 역할표(선호도)와 인계 계약의 정본이다. 뮤즈·피클이 아이디어·MVP·인수인계를 맡고, PC에서 agy가 개발, Claude가 검증, Codex가 보조한다.
- `docs/HANDOFF.md`는 인수인계 문서다. 작업 시작 전에 먼저 읽는다.

## 규칙 요약

- 커밋: Conventional Commits, 한국어 명령형, 본문에는 왜 했는지, 푸터에 `Spec:`/`Refs:`.
- 작업 시작 전 동기화: `git fetch` 후 `git pull --ff-only`. PC와 외부(뮤즈·피클)에서 같은 브랜치를 동시에 건드리지 않는다.
- 검증: `npm run check` (build + verify), `npm run typecheck`.

## 명령어

- `npm run build` / `npm run verify` / `npm run check` / `npm run preview` / `npm run typecheck`
- `npm run data:build` / `data:check` — Python 데이터 파이프라인
