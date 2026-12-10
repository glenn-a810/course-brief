---
name: "speckit-implement"
description: "agy가 tasks.md를 읽고 작업 단위로 구현한다"
argument-hint: "Optional implementation guidance or task filter"
compatibility: "Requires spec-kit project structure with .specify/ directory. agy(Antigravity CLI)용."
user-invocable: true
disable-model-invocation: false
---

## User Input

```text
$ARGUMENTS
```

비어 있지 않으면 진행 전에 반드시 반영한다.

## Outline

0. **확장 훅 확인**: `.specify/extensions.yml`이 있으면 읽고 `hooks.before_implement`를 확인한다. 없으면 넘어간다. 완료 보고 전에는 `hooks.after_implement`를 같은 방식으로 확인한다.
1. 전제 확인: `.specify/scripts/bash/check-prerequisites.sh --json --require-tasks --include-tasks`를 리포 루트에서 실행하고 FEATURE_DIR과 AVAILABLE_DOCS를 파악한다. 모든 경로는 절대경로로 쓴다. (Windows에서는 Git Bash에서 실행한다.)
2. **체크리스트 확인** (FEATURE_DIR/checklists/가 있으면): 체크박스 상태는 읽기 전용 관문으로 본다. 미체크 항목이 있으면 표로 보여주고 사용자에게 진행 여부를 묻고 기다린다. "아니오"면 멈춘다. 전부 체크됐으면 바로 3단계로 간다. 체크리스트 파일은 고치지 않는다.
3. 구현 맥락을 읽는다:
   - **필수**: tasks.md (작업 목록 전체), plan.md (스택·구조)
   - **있으면**: data-model.md, contracts/, research.md, .specify/memory/constitution.md, quickstart.md
4. **무시 파일 확인**: `.gitignore`가 있으면 기술 스택에 맞는 필수 패턴이 있는지 확인하고, 빠진 것만 덧붙인다. 없으면 만든다.
5. tasks.md를 분석한다: 단계(Setup·Tests·Core·Integration·Polish), 의존성(순차·병렬 [P]), 작업별 ID·설명·파일 경로.
6. 단계별로 실행한다: 한 단계를 끝낸 뒤 다음 단계로 간다. 순차 작업은 순서대로, [P] 표시 병렬 작업은 함께 실행할 수 있다. 테스트 작업을 해당 구현 작업보다 먼저 실행한다(TDD). 같은 파일을 건드리는 작업은 순차로 한다. 각 단계가 끝나면 완료를 확인한다.
7. 실행 규칙: Setup 먼저 → 테스트 → 핵심 구현 → 통합 → 다듬기·검증.
8. 진행 보고·오류 처리: 작업이 끝날 때마다 진행 상황을 보고한다. 순차 작업이 실패하면 멈춘다. 병렬 작업은 성공한 것은 이어가고 실패한 것을 보고한다. 완료한 작업은 tasks.md에서 `[X]`로 표시한다.
9. 완료 검증: 모든 필수 작업이 끝났는지, 구현이 스펙·계획·테스트 범위를 만족하는지 확인한다. tasks.md가 불완전하면 `/speckit-tasks`로 다시 만들 것을 제안한다.

## 커밋

- 작업 단위로 커밋한다. Conventional Commits 1.0.0, 한국어 명령형, 마침표 없음, 72자 이내. 본문에는 "무엇"이 아니라 "왜". 푸터는 git trailer 형식(`Spec: specs/001-auth/`, `Refs: #12`).
- 커밋은 agy만 한다. Codex의 보조는 제안·패치로 받아 agy가 적용한다.

## 하지 말 것

- spec.md·plan.md를 임의로 바꾸지 않는다. 틀렸다고 느껴지면 바꾸지 않고 보고하고 멈춘다.
- tasks.md에 없는 작업을 임의로 추가하지 않는다. 필요하면 보고한다.
- 스펙 밖 개선을 임의로 하지 않는다. 보고만 한다.

## Completion Report

완료한 작업과 검증 결과를 요약해서 보고한다.

## Done When

- [ ] tasks.md의 모든 작업이 완료되고 `[X]`로 표시됐다
- [ ] 구현이 스펙·계획·테스트 범위를 만족한다
- [ ] 완료 보고를 했다
