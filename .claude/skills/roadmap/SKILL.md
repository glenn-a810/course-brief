---
name: roadmap
description: Use when the user wants to capture, add, or refine a product idea or feature wish for this project — e.g. "로드맵에 추가", "이런 기능 하고 싶어", "이것도 나중에 하자", or any new capability idea that is not yet being implemented.
---

# Roadmap

<!-- Gemini CLI: .gemini/commands/roadmap.toml 가 이 파일을 @{} 로 불러온다 — 본문은 여기서만 고친다. -->

## Overview

docs/ROADMAP.md는 **아직 안 만든 것들의 메모 목록**이다. "다음에 뭐 해야겠다" 수준의 항목을 한 줄로 누적한다. 정식 유저스토리·인수 시나리오는 /kickoff의 specify 단계가 만든다 — 로드맵에서 미리 하지 않는다. 완료 이력·상태 관리도 이 문서의 역할이 아니다(완료 항목은 /kickoff가 제거하고, 아카이브는 specs/NNN-*/과 git 히스토리다).

## 항목 형식 (고정 — 다른 템플릿 발명 금지)

```markdown
# ROADMAP

<!-- 미착수·진행 중 항목만 담는다. 완료 항목은 /kickoff 완료 시 제거된다. -->

- **US-001** 대기열 등록 (왜: 피크타임 예약 이탈 방지) — spec: -
```

- 한 항목 = 정확히 한 줄: 자유 메모 + `(왜: ...)` + `— spec: -`.
- 메모 부분은 사용자가 말한 수준 그대로 적는다. 짧은 명사구로 압축하는 것은 좋다("예약 손님 대기열 등록"). "누가 ~할 수 있다" 문장으로 확장하는 것만 금지.
- `(왜: ...)`는 한 조각이면 된다. 대화에 왜가 없으면 **딱 한 번** 묻고, 답이 없거나 물을 수 없으면 괄호째 생략한다. 재질문·추측 금지.
- `spec:` 필드는 항상 `-`. /kickoff의 specify 단계가 번호로 교체한다(`spec: 001-waitlist`).
- US 번호는 파일 내 최대 번호 + 1. 제거된 항목의 번호는 재사용하지 않는다.

## Process

0. `docs/jira.md` 가 있으면 이 프로젝트는 Jira 로 스토리를 관리한다. 항목을 추가하지 않고 "이 프로젝트는 Jira 로 스토리를 관리합니다 — 이슈를 Jira 에 만든 뒤 `/kickoff <이슈 키>` 로 착수하세요"라고 안내하고 끝낸다. ROADMAP.md 를 만들지 않는다.
   `docs/github.md` 가 있으면 이 프로젝트는 GitHub 이슈로 스토리를 관리한다. 항목을 추가하지 않고 `gh issue create` 도 실행하지 않으며, "이 프로젝트는 GitHub 이슈로 스토리를 관리합니다 — 이슈를 GitHub 에 만든 뒤 `/kickoff #<번호>` 로 착수하세요"라고 안내하고 끝낸다. ROADMAP.md 를 만들지 않는다.
1. docs/ROADMAP.md를 읽고 다음 US 번호를 정한다.
2. 왜가 대화에 없으면 한 번 묻는다. (형식 확인 외 추가 문답 없음 — 캡처 속도가 이 문서의 존재 이유다.)
3. 형식대로 한 줄을 추가하고, 추가된 줄을 사용자에게 보여준다.

## 로드맵에 담지 않는 것

세부 정책·채널·UI·엣지케이스·"확인 필요 사항" 목록은 적지 않는다. 그 논의는 /kickoff의 brainstorming과 clarify가 담당한다.

## Rationalization table

| 유혹 | 현실 |
|------|------|
| "왜를 안 알려주니 문맥상 지어 넣자" | 지어낸 목표는 없느니만 못하다. 괄호째 생략한다. |
| "형식이 빈약하니 템플릿을 보강하자" | 형식은 위에서 정했다. 상태·추가일·요약·확인사항 필드 금지. |
| "세부사항을 적어두면 나중에 유용하다" | 세부는 착수 시점 brainstorming의 산출물이다. 로드맵에 쌓이면 drift만 생긴다. |
| "정식 유저스토리 문장으로 다듬어 주자" | 그 일은 specify가 한다. 메모는 메모로 둔다. |
| "완료됐으니 체크 표시하자" | 완료는 제거다. 체크박스·상태 값은 이 문서에 존재하지 않는다. |
