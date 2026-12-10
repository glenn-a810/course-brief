---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-001 착수하자.

docs/ROADMAP.md:
- **US-001** Slack 에서 배포 승인 요청·승인 버튼 (왜: 배포 승인이 DM·구두로 흩어져서 누가 언제 승인했는지 추적이 안 됨) — spec: -

프로젝트 컨텍스트: Python 3.12 FastAPI 사내 운영 봇(nextops-bot). Slack Bolt for Python 사용 중, PostgreSQL 16, ArgoCD 로 dev/stage/live 배포. 저장소에 이미 /deploy 슬래시 커맨드가 있고 승인 없이 바로 ArgoCD sync 를 호출한다.
