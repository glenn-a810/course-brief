---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-003 착수하자.

docs/ROADMAP.md:
- **US-003** 알람 발생 시 연결된 런북을 자동 실행 (왜: 새벽 알람마다 사람이 런북 보고 같은 명령을 손으로 침) — spec: -

프로젝트 컨텍스트: Python 3.12 사내 운영 자동화 저장소. 알람은 Alertmanager 웹훅으로 들어오고, 런북은 Confluence 페이지 + Ansible 플레이북으로 관리된다. 플레이북 실행은 AWX(Ansible Tower) API 로 할 수 있다.
