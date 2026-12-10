# agents.md — 멀티 에이전트 워크플로

이 저장소는 여러 AI가 나눠서 작업한다. 역할은 선호도이며 고정 배정이 아니다. 작업과 각 AI의 사용량에 따라 바뀔 수 있다. 고정되는 것은 인계 산출물이다.

## 역할표

| 에이전트 | 맡는 일 | 들어가는 것 | 내보내는 것 |
|---|---|---|---|
| 뮤즈·피클 (실행형 대화 AI) | 아이디어 정립, 초기 MVP, 인수인계 문서 작성. PC 밖에 있을 때는 추가 기능·검수·테스트 | 대화, 리포 | 설계문서(`docs/concepts/`), MVP 코드, `docs/HANDOFF.md` |
| Claude | 설계(specify·clarify·plan·tasks), 검증(converge·코드 리뷰) | 설계문서, 스펙 | spec.md·plan.md·tasks.md, 검증 결과·수정 목록 |
| agy | 개발. tasks.md를 순서대로 구현 | spec·plan·tasks | 구현 코드, 커밋 |
| Codex (GPT, 웹 아님) | 개발 보조. 조사·제안·작은 수정 | spec·plan·tasks, 코드 | 제안·패치 (커밋은 하지 않는다) |

## 인계 계약

### H1 — 대화 → 설계
뮤즈·피클과의 대화로 아이디어를 정립하고 설계문서를 `docs/concepts/<slug>.md`로 남긴다. 들어갈 것: 목적, 결정한 것, 열린 질문. 설계문서가 이미 있으면 그걸 입력으로 쓴다.

### H2 — 설계 → 개발
Claude가 `specs/<번호>-<이름>/` 아래 spec.md, plan.md, tasks.md를 만든다. tasks.md는 자립형으로 쓴다. 작업마다 목표·대상 파일·수용 기준·검증 명령을 적는다. agy는 tasks.md만 보고도 구현할 수 있어야 한다. 스펙이 틀렸다고 느껴지면 agy가 임의로 바꾸지 않고 보고한다.

### H3 — 개발 중 보조
Codex는 조사·제안·작은 수정을 맡는다. 제안과 패치 형태로 agy에게 넘기고, 적용 여부는 agy가 정한다. 커밋은 agy만 한다. 같은 파일을 두 에이전트가 동시에 쓰지 않는다.

### H4 — 개발 → 검증
agy가 완료한 작업 목록, 테스트 결과, 알려진 문제를 Claude에게 넘긴다. Claude는 converge 1회와 코드 리뷰 1회로 검증한다. 수용한 지적 중 diff 안의 결함만 고치고, 나머지는 보고만 한다. 수정 목록은 다시 agy에게 간다.

### H5 — 버그 수정
풀 파이프라인을 타지 않는다. agy가 수정하고, Codex가 보조하고, Claude가 diff만 리뷰한다. 수정 범위는 버그와 직접 관련된 것만으로 한정한다.

## 동기화 규칙

- 작업 시작 전 default branch에서 `git fetch` 후 fast-forward 가능하면 `git pull --ff-only`로 맞춘다. 미커밋 변경이 있거나 fast-forward가 불가능하면 강제 병합·리셋하지 말고 사용자에게 확인받는다.
- PC와 외부(뮤즈·피클)에서 같은 브랜치를 동시에 건드리지 않는다.
- 작업 시작 전 `docs/HANDOFF.md`(있으면)를 먼저 읽는다.

## 커밋 규칙

Conventional Commits 1.0.0. 형식 `<type>[(scope)]: <설명>`, 빈 줄 뒤 본문·푸터 필수. 설명은 한국어 명령형, 마침표 없음, 72자 이내. 본문에는 "무엇"이 아니라 "왜". 푸터는 git trailer 형식(`Spec: specs/001-auth/`, `Refs: #12`). `chore: wip` 같은 무의미 커밋 금지. 한 커밋 = 한 논리적 변경. 상세는 `CLAUDE.md`.

## 헌법

`.specify/memory/constitution.md`는 이 프로젝트의 불변 규칙을 적는 곳이다. 비어 있으면 `/speckit.constitution`으로 채운다. 헌법을 바꾸면 스키마·API·헌법 불변 규칙 변경이므로 커밋에 `BREAKING CHANGE:` 푸터가 필요하다.
