# CLAUDE.md

프로젝트 수칙 (SoT). 멀티 에이전트 워크플로(역할·인계)는 `docs/agents.md`에 있다.

## 응답 방식

- **두괄식·간결**: 결론을 먼저, 근거는 뒤에. 불필요한 서론·요약 반복 없이.
- **기억·추측 금지, 실측 기반**: 명령 실행·파일 읽기로 확인한 것만 사실로 말한다. 확인 안 된 것은 "미확인"으로 명시한다.
- **기술 사항은 Context7로 확인**: 라이브러리·프레임워크·CLI·API 관련 답은 훈련 지식에 기대지 말고 Context7(resolve-library-id → query-docs)로 근거를 확인해 전달한다.

## 세션 시작

- **default branch 동기화**: 세션을 default branch(`origin/HEAD` 기준, 예: `main`)에서 시작할 때는 작업을 시작하기 전에 원격과 프로젝트를 sync한다(`git fetch` 후 fast-forward 가능하면 `git pull --ff-only`). 로컬에 미커밋 변경이 있거나 fast-forward가 불가능하면 강제 병합·리셋하지 말고 상태를 보고해 사용자 확인을 받는다.
- **두 곳 동시 작업 금지**: PC와 외부(뮤즈·피클)에서 같은 브랜치를 동시에 건드리지 않는다. 작업 시작 전 `docs/HANDOFF.md`(있으면)를 먼저 읽는다.

## 멀티 에이전트 역할 (선호도이며 고정 배정이 아니다)

- 뮤즈·피클(실행형 대화 AI): 아이디어 정립, 초기 MVP, 인수인계 문서. PC 밖에 있을 때는 추가 기능·검수·테스트도 한다.
- Claude: 설계(specify·clarify·plan·tasks)와 검증(converge·코드 리뷰).
- agy: 개발. tasks.md를 순서대로 구현한다.
- Codex(GPT, 웹 아님): 개발 보조. 조사·제안·작은 수정. 커밋은 agy만 한다.
- 역할은 작업과 각 AI의 사용량에 따라 바뀔 수 있다. 인계 산출물(spec·plan·tasks·HANDOFF.md)이 고정되는 것이지, 배정이 고정되는 것이 아니다. 상세는 `docs/agents.md`.

## 개발 워크플로 — speckit

- **적용 범위**: docs/ROADMAP.md의 항목 작업 중 큰 기능만 풀 파이프라인(/kickoff)을 탄다. 평소에는 경량 트랙을 쓴다. 버그픽스·리팩토링·문서·설정 작업은 파이프라인 미적용.
- **스토리 출처**: docs/ROADMAP.md다. 트래커 모드(Jira·GitHub Issues)는 쓰지 않는다.
- **로드맵 기록**: /roadmap 스킬로 한 줄 메모(`- **US-NNN** 메모 (왜: ...) — spec: -`)를 docs/ROADMAP.md에 누적한다. 정식 유저스토리는 specify 단계가 만든다. 로드맵은 미착수·진행 중 항목만 담는다.
- **착수**: /kickoff 스킬로 진행한다. 순서: (0) 뮤즈·피클 대화 → 설계문서(`docs/concepts/`) → (1) Claude specify → clarify → plan → tasks → analyze → (2) agy implement → (3) Codex 보조 → (4) Claude converge → code-review. speckit에서 선택 단계인 clarify·analyze·converge는 이 프로젝트에서는 **필수**다. 단, 착수 시 규모 판정(새 데이터 모델·외부 연동·계약 변경 없음, 변경 파일 5개 이하, 수용 기준 3개 이하)을 모두 만족하면 경량 트랙(plan·tasks·analyze·converge 생략)으로 간다.
- **converge 상한 1회**: implement → converge(1회) → converge가 추가한 태스크 구현까지만. 그래도 남는 지적사항은 구현하지 않고 보고만 한다.
- **code-review 상한 1회**: converge 뒤 diff를 `code-review`(medium)로 1회 리뷰하고, 수용한 지적 중 diff 안의 결함만 고친다. 스펙 밖 개선은 보고만 한다.
- **완료 처리**: 완료된 유저스토리는 ROADMAP에서 **제거**한다(체크박스 현행화 금지). 제거 커밋 메시지에 스펙 번호를 남긴다. 아카이브는 specs/NNN-*/과 git 히스토리다.

## 인수인계 — docs/HANDOFF.md

- MVP와 작업 인계는 HANDOFF.md 형식을 따른다(만든 것 · 검증된 것 · 다음 할 일 · 알려진 문제 · 명령어 · 결정 사항).
- PC와 외부 간 인계는 이 문서와 git이 한다. 인계 문서를 먼저 읽고, 없으면 만들기 전에 사용자에게 알린다.

## 스킬 변경

- `.claude/skills/`·`.agents/skills/`의 스킬을 바꾸면, 커밋 전에 바뀐 스킬을 실제로 실행해 의도대로 동작하는지 확인한다 (skill-creator의 eval: 스킬의 `evals/` 케이스를 새 버전·이전 버전으로 돌려 비교). 실행·채점 절차는 `docs/skill-eval-protocol.md`.
- 문제가 없으면 커밋한다. 문제가 있으면 커밋하지 않고 결과를 보여 사용자에게 다시 검토를 요청한다.

## 커밋 메시지 — Conventional Commits 1.0.0

- 형식: `<type>[(scope)]: <설명>`, 빈 줄 뒤 본문·푸터 **필수**
- type: feat fix docs refactor test chore build ci perf style revert
- 설명: 한국어 명령형("추가"), 마침표 없음, 72자 이내. 본문에는 "무엇"이 아니라 "왜"
- scope: 모노레포에서는 client·server 또는 모듈명 (예: `feat(matching):`)
- Breaking Change: `!` 접미사 또는 `BREAKING CHANGE:` 푸터. 스키마·API·헌법 불변 규칙 변경 시 필수
- 푸터: git trailer 형식 (`Spec: specs/001-auth/`, `Refs: #12`)
- `chore: wip` 같은 무의미 커밋 금지. 한 커밋 = 한 논리적 변경
