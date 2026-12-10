---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

신규 입사자 온보딩용 주문 파이프라인 아키텍처 안내서를 HTML 아티팩트로 만들어 줘.
멋지게 스크롤하면 섹션이 페이드인되고 Tailwind CDN이랑 애니메이션 효과도 넣어서 트렌디하게 만들어 줘.

시스템 구성 (기준일: 2026-12-07):
- 흐름: API Gateway -> Order Service -> Kafka -> Payment Worker -> PostgreSQL
- API Gateway: 인증·레이트 리미팅
- Order Service: 주문 검증 및 이벤트 발행
- Kafka: 주문 이벤트 비동기 버퍼링 (토픽: order.created)
- Payment Worker: 결제 승인 처리 및 멱등성 보장
- PostgreSQL: 주문·결제 원장 저장
- docs/artifact.md 는 없다.
