---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-012 착수하자.

docs/ROADMAP.md:
- **US-012** 헬스 체크 응답에 앱 버전 추가 (왜: 배포 직후 지금 떠 있는 게 어느 버전인지 확인할 방법이 없음) — spec: -

프로젝트 컨텍스트: Node.js 20 + Express + TypeScript API 서버 opsboard. 관련 파일:
- src/routes/health.ts — `GET /health` 가 `{"status":"ok"}` 반환. 모니터링 시스템이 status 필드만 읽는다
- package.json — version "2.3.1"
- test/health.test.ts — supertest 1건
