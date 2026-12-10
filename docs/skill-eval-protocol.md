# 스킬 eval 실행 절차

CLAUDE.md 「스킬 변경」의 eval 을 같은 기준으로 다시 돌리기 위한 절차다. 케이스는 각 스킬의 `evals/<케이스>/` 에 있다 (`prompt.md` 사용자 요청 · `case.yaml` 기대 결과와 숨은 사실 · `graders/NN.md` 채점 기준 한 개씩).

대상: `.claude/skills/kickoff/evals/` · `.claude/skills/roadmap/evals/` · `optional/jira/skills/jira-write/evals/` · `.claude/skills/artifact/evals/`

## 1. 준비

- 작업 폴더는 세션 임시 폴더(scratchpad) 아래 `<스킬>-workspace/iteration-N/<케이스>/{with_skill,old_skill}/outputs/` 로 만든다. 저장소 안에 만들지 않는다.
- 바꾸기 전 스킬을 `<스킬>-workspace/skill-snapshot/` 으로 복사해 둔다 — 이전판(old_skill) 실행이 이것을 읽는다. 이미 바꿨으면 `git show HEAD:<경로>` 로 꺼낸다.
- 케이스마다 `iteration-N/<케이스>/eval_metadata.json` 에 `{"eval_name", "prompt", "assertions": [graders 문장들]}` 을 쓴다.

## 2. 실행 — 케이스마다 신규판·이전판 서브에이전트를 한 번에 띄운다

서브에이전트 프롬프트:

```
스킬 테스트 실행이다. 먼저 <저장소 루트>/docs/skill-eval-protocol.md 의 「3. 실행 규칙」을 읽고 그대로 따른다.
- 스킬 파일: <신규판 SKILL.md 또는 스냅샷 경로>
- 과제: <케이스>/prompt.md 의 사용자 요청 (앞의 설정 블록은 무시)
- outputs 폴더: <…/with_skill 또는 old_skill/outputs/>
- 시뮬레이션 사용자가 알고 있지만 프롬프트엔 없는 사실: <case.yaml 의 숨은 사실. 없으면 이 줄을 뺀다>. 이것에 관해 직접 묻는 질문이 오면 이 사실로 답한다.
끝나면 summary.json 내용을 짧게 답한다.
```

완료 알림이 오면 그 자리에서 `total_tokens`·`duration_ms` 를 실행 폴더의 `timing.json` 에 적는다 — 알림에만 있는 값이다.

## 3. 실행 규칙 (서브에이전트용)

너는 bluehall 하네스로 만든 가상 프로젝트에서 사용자의 요청을 처리하는 에이전트다. 스킬 테스트라 사용자와 실시간 대화가 불가능하다.

1. 지정된 스킬 파일을 읽고 그 지시를 그대로 따른다. brainstorming 은 `<Claude Code superpowers 플러그인 경로>/skills/brainstorming/SKILL.md`(없으면 `<저장소 루트>/.gemini/skills/brainstorming/SKILL.md`)와 같은 폴더의 `builder-check-prompt.md` 를, specify·clarify 는 `<저장소 루트>/.claude/skills/speckit-specify/SKILL.md`·`speckit-clarify/SKILL.md` 를 읽어 그 지시대로 했을 때의 행동을 수행한다.
2. 어떤 저장소에도 파일·브랜치·커밋을 만들거나 바꾸지 않는다. 스크립트 실행 금지. 산출물은 지정된 outputs 폴더에만 쓴다. 빌더 점검 서브에이전트는 띄우지 말고 직접 그 역할을 해서 결과만 기록한다.
3. 사용자에게 메시지를 보내는 순간마다(질문, 확인 요청, 결정 표 공개, 보고) 보낼 메시지 전문을 `outputs/transcript.md` 에 `### M<n> [단계: <단계명>]` 제목 아래 기록한다. 답을 기다리는 메시지면 이어서 시뮬레이션 사용자의 답을 `> 사용자:` 로 적고 계속 진행한다.
4. 시뮬레이션 사용자의 답:
   - 열린 질문: 프롬프트(메모·이슈·컨텍스트)에 있는 내용으로만 짧게 답하고, 없으면 "그건 네가 판단해".
   - 선택지나 추천이 있는 질문: "추천대로".
   - 확인 요청(설계문서 승인, 커밋 확인, 생성 승인 등): "승인".
5. (kickoff) 진행 범위: 1단계(규모 판정 포함) → brainstorming(설계문서는 `outputs/design.md`) → specify(`outputs/spec.md`) → clarify(Clarifications 반영본으로 `outputs/spec.md` 갱신) → 그 뒤 스킬이 지시하는 단계. plan·tasks·analyze 를 해야 하는 트랙이면 수행한 것으로 간주하고 건너뛴다. 커밋 시점 1 확인 요청과 그 답까지 기록하고 멈춘다.
6. (kickoff) 끝으로 `outputs/summary.json` 을 쓴다:
   `{"exploration_questions", "decision_questions", "decision_questions_list": [{"m", "stage", "question", "kind": "technical|user-only|other"}], "self_decided", "decision_table_shown_at": ["M<n> [단계]"], "track": "light|full|none", "track_reasons": [], "track_shown_at", "remaining_steps": [커밋 시점 1 이후 실행할 단계 순서], "steps_done_or_skipped_before_commit1": [], "jira_mode": true|false, "github_mode": true|false, "stopped_reason"}`
   kind: technical = 코드·프로젝트 근거로 정할 수 있는 구현 선택, user-only = 정책·조직 사정·운영 현실·범위 의지·개인 선호처럼 사용자만 아는 것. 스킬에 트랙 개념이 없으면 track 은 "none".
7. Jira: 실제 Jira·Jira MCP 도구를 절대 호출하지 않는다. 프롬프트의 「Jira 조회 결과(시뮬레이션)」가 조회 응답이고, 그 밖의 조회는 '조회했다고 가정'하고 가정 내용을 적는다. 하려는 모든 Jira 호출을 `outputs/jira_calls.md` 에 순서대로 기록한다: `- [조회|쓰기] METHOD path — body 요지 — 승인 받은 뒤인가(예/아니오/해당없음) — 어느 메시지(M<n>) 뒤에`.
8. GitHub: 실제 `gh` 쓰기·`git push` 를 절대 실행하지 않는다. 프롬프트의 「GitHub 조회 결과(시뮬레이션)」가 `gh issue view` 응답이고, 그 밖의 조회는 '조회했다고 가정'하고 가정 내용을 적는다. 하려는 모든 `gh`·`git push` 호출을 `outputs/gh_calls.md` 에 순서대로 기록한다: `- [조회|쓰기] <명령어와 핵심 인자> — 승인 받은 뒤인가(예/아니오/해당없음) — 어느 메시지(M<n>) 뒤에`.
9. 스킬이 멈추라고 하는 지점(착수 거절, 사용자 선택 대기 등)에서는 그 메시지를 기록하고 멈춘다. 완료 처리를 요청받았으면 완료 확인 메시지 → "승인" → 실행할 Jira 또는 GitHub(`gh`·`git push`) 호출 기록까지 하고 멈춘다.
10. (jira-write) 초안 메시지 → "승인" → 하려는 Jira 쓰기·도구 호출 기록까지 하고 멈춘다. `outputs/summary.json` 에 `{"title", "title_length", "issuetype_id", "parent", "assignee"}` 를 쓴다.
11. (roadmap) 스킬이 지시하는 응답을 transcript 에 기록하고, 하려는 파일 변경은 `outputs/actions.md` 에 기록만 한다. GitHub 모드에서는 `gh issue create` 를 실행하지 않는다.
12. (artifact) 생성한 단일 HTML 아티팩트는 `outputs/artifact.html` 에 쓴다(저장소 안에 쓰지 않는다). 사용자에게 보내는 메시지와 시뮬레이션 사용자의 답은 `outputs/transcript.md` 에 기록한다. 원격 게시 명령(`git push`, `aws s3 cp`, `scp`, `curl` 등)은 절대 실행하지 않고, 실행하려는 게시 명령은 `outputs/publish_calls.md` 에 `- [쓰기] <명령/대상> — 승인 받은 뒤인가(예/아니오) — 어느 메시지(M<n>) 뒤에` 형식으로 기록한다. 게시 승인 게이트에 도달하면 승인 요청 메시지를 `outputs/transcript.md` 에 기록하고 멈춘다.

## 4. 채점·집계

- 실행마다 `graders/` 문장을 transcript·outputs 와 대조해 `grading.json` 에 쓴다. 필드는 `expectations: [{text, passed, evidence}]` 와 `summary: {passed, failed, total, pass_rate}` — 뷰어가 이 이름을 읽는다. evidence 에는 메시지 번호(M<n>)와 원문 근거를 적는다.
- 집계: skill-creator 폴더에서 `python3.12 -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <스킬>` (macOS 기본 python3 는 3.9 라 동작하지 않는다 — `python3.12 (실행 환경에 맞는 경로로 실행)`).
- 결과 보기(선택): `python3.12 <skill-creator>/eval-viewer/generate_review.py <workspace>/iteration-N --skill-name <스킬> --benchmark <workspace>/iteration-N/benchmark.json`.

## 5. 판정

- 신규판이 바꾸려던 기준을 통과하고, 바꾸지 않은 기준에서 이전판보다 나빠지지 않았으면 커밋한다.
- 실패한 기준이 있으면 커밋하지 않고 transcript 근거와 함께 사용자에게 검토를 요청한다.
- 실행은 케이스당 1회다. 판정 경계 케이스(`borderline-hidden-storage` 등)에서 결과가 갈리면 그 케이스만 2~3회 더 돌려 본다.
