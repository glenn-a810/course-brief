---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-002 착수하자.

docs/ROADMAP.md:
- **US-002** 컨테이너 이미지 취약점 스캔 결과를 Jira 이슈로 자동 생성 (왜: 스캔 리포트를 아무도 안 열어봐서 조치가 안 됨) — spec: -

프로젝트 컨텍스트: Python 3.12 사내 DevSecOps 도구 저장소. Harbor 레지스트리가 Trivy 로 이미지를 스캔하고 웹훅을 보낼 수 있다. Jira Cloud 프로젝트 키 NEXTOPS, Jira REST 클라이언트 모듈이 이미 있다. 배치 작업은 Kubernetes CronJob 으로 돌린다.
