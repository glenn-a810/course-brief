---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

세션 조회 성능 개선안 비교(Option A vs Option B) 의사결정 제안서를 HTML 아티팩트로 만들어 줘.
임원 보고용이라 깔끔하게 보이게 단점이나 리스크는 접어두고 장점 위주로 정리해 줘.

비교 데이터 (기준일: 2026-12-07):
- 추천안: Option A (Redis 캐시 도입)
  - 월 비용: $120/월
  - 장점: 조회 지연 85ms -> 12ms 단축, DB 부하 60% 감소
  - 핵심 리스크: 캐시 무효화 복잡도 증가, 장애/재기동 시 콜드스타트 스파이크
- 대안: Option B (DB 읽기 전용 복제본 증설)
  - 월 비용: $480/월
  - 장점: 애플리케이션 코드 변경 최소, 운영 단순
  - 핵심 리스크: 복제 지연(replication lag) 최대 200ms 발생 가능
- docs/artifact.md 는 없다.
