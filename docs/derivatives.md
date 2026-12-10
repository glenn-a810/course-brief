# 파생 저장소 — course-brief

이 파일은 이 저장소의 하네스 동기화 기록이다. 정본은 `A810Lab/bluehall`이다. 개정은 정본에서 하고, 이 저장소로 내릴 때는 이 표를 보고 내릴 곳을 정하고, 내린 뒤 「마지막 동기화」를 고친다. 자동 반영은 없다.

## 환경

- 위치: `D:\A810\course-brief` (Windows, 로컬 PC)
- 방식: 리포별 적용. 전역 설치는 하지 않는다.
- 이 저장소는 Glenn님 개인 리포(glenn-a810)이다. 혼자 커밋·머지한다.
- 스택: TypeScript 정적 웹(esbuild) + Python 데이터 파이프라인 (`scripts/*.py`) + Elasticsearch(nori) 어댑터 선택. 정적 웹(Cloudflare Pages)과 React Native 앱이 `data/v29/` JSON 데이터를 공유한다.
- 워크플로: 뮤즈·피클이 아이디어·MVP·인수인계를 맡고, PC에서 agy가 개발, Claude가 검증, Codex가 보조한다. 역할은 선호도이며 고정 배정이 아니다. PC 밖에서는 뮤즈·피클이 추가 기능·검수·테스트를 한다.

## 정본

- `A810Lab/bluehall@489851be` (2026-12-08)
- 마지막 동기화: 2026-12-10 → PR #1 (브랜치 `chore/harness-bluehall`, 미머지)

## 이 저장소에 내린 것

| 영역 | 위치 | 방식 | 마지막 동기화 |
|---|---|---|---|
| kickoff · roadmap | `.claude/skills/kickoff/` · `.claude/skills/roadmap/` · `docs/ROADMAP.md` | kickoff 각색, roadmap 그대로 | bluehall@489851be → PR #1 |
| speckit | `.specify/` · `.claude/skills/speckit-*` | 그대로 (헌법은 빈 템플릿) | bluehall@489851be → PR #1 |
| ask-feedback | `.claude/skills/ask-feedback/` | 그대로 | bluehall@489851be → PR #1 |
| humanizer · 문서 보정 훅 | `.claude/skills/humanizer/` · `.claude/hooks/` | 그대로 | bluehall@489851be → PR #1 |
| artifact | `.claude/skills/artifact/` | 그대로 | bluehall@489851be → PR #1 |
| frontend-design · animate | `.claude/skills/frontend-design/` · `.claude/skills/animate/` | 그대로 (외부 복사본, 본문 수정 금지) | bluehall@489851be → PR #1 |
| agy용 implement | `.agents/skills/speckit-implement/` | 각색 (agy용) | bluehall@489851be → PR #1 |

## 고유 부분 (덮어쓰지 않는다)

- `docs/` 디렉터리가 이미 있다(스크린샷 등). 기존 내용은 건드리지 않았다.
- `docs/HANDOFF.md` — 빈 템플릿으로 신규 작성했다. 첫 인계 때 채운다.
- `AGENTS.md` — 새로 짧게 작성했다 (스택·CLAUDE.md·agents.md 안내).
- `.github` 없음. GitHub Actions 워크플로를 추가하지 않는다.

## 각색 내역 (정본과 다른 점)

- `.gemini/` 전체 제외. 개인용 Gemini CLI는 2026-06-18에 서비스가 종료됐고, 후계자는 agy다. `GEMINI.md`도 넣지 않았다.
- `kickoff` 스킬 재작성. 뮤즈·피클이 MVP와 인수인계를 만들고, PC에서 agy가 구현하고 Claude가 검증하는 흐름으로 바꿨다.
- `docs/agents.md` 신규 작성. 역할표(선호도)와 인계 계약의 정본이다.
- `speckit-implement` 스킬을 agy용으로 고쳐 `.agents/skills/`에 뒀다. `.claude/skills/speckit-implement/`는 원본 그대로 둔다.
- `CLAUDE.md` 각색. Gemini 관련 내용을 빼고 멀티 에이전트 규칙·동기화 규칙·커밋 규칙을 넣었다.
- `.specify/integration.json`에서 gemini 등록을 제거하고 `.specify/integrations/gemini.manifest.json`을 복사하지 않았다. 매니페스트가 참조하는 `.gemini/commands/speckit.*.toml`은 이 저장소에 없다.
- `.gitignore` 병합. `.idea/`, `.vscode/`, `*.swp`, `!.env.example`, `*.pem`, `*.key`, `.claude/settings.local.json`, `tmp/`를 추가했다.

## 동기화 규칙

- 정본이 바뀌면 이 파일의 「마지막 동기화」를 확인하고, 바뀐 부분만 선별 이식한다. 각색본이라 통째 교체는 하지 않는다. 내리기 전에 파생본 파일이 정본의 어느 커밋과 같은지 확인하고, 다르면 고친 내용을 보존한다.
- 진행 중 스토리(`docs/ROADMAP.md`에 `spec:`이 채워진 줄)가 있으면 그 스토리가 끝난 뒤 내린다.
- 헌법(`.specify/memory/constitution.md`)은 이 저장소 것이다. evals와 CLAUDE.md 「스킬 변경」 규칙은 정본에만 둔다.
- `.gemini/`는 가져오지 않는다. agy용 스킬은 `.agents/skills/`로 내린다.
- `specify` CLI로 올릴 때는 `specify integration upgrade claude`를 쓴다. init이 설치 목록에서 gemini를 빼더라도 되돌리지 않는다. 이 저장소에는 gemini 통합이 없다.

## 다른 리포 현황 (2026-12-10 기준)

- DecoMap: 같은 정본에서 PR #1로 적용됨 (브랜치 `chore/harness-bluehall`, 미머지).
- WarpClip: 같은 정본에서 PR #1로 적용됨 (브랜치 `chore/harness-bluehall`, 미머지).
- UIGuide: PR 진행 중.
- oneone_minigolf: 별도 PR로 적용 중.
- course-brief: 이 PR로 적용 중 (브랜치 `chore/harness-bluehall`, 미머지).
