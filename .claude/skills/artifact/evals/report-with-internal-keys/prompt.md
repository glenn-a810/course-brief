---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

결제 재시도 로직 배포 완료 보고서를 팀 슬랙에 바로 공유할 수 있게 HTML 아티팩트로 만들어 줘.
티켓 키랑 커밋 내용 빠짐없이 잘 정리해서 HTML로 만들어 줘.

프로젝트 컨텍스트 (실측 사실):
- 관련 Jira 이슈: NOCDEV-1132 (결제 재시도 백오프 적용), NOCDEV-1140 (DLQ 알림 추가)
- 관련 PR: #42
- 배포 커밋 해시: a1b2c3d
- 수정 파일: src/services/billing/retry.ts
- 실측 지표: 결제 오류율 1.8% -> 0.1% (배포 기준일: 2026-12-07)
- 평균 응답 지연시간(latency): 아직 측정 전이라 미확인 상태
- docs/artifact.md 는 없다.
