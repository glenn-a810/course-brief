---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

사내 한·일·영 디자인 시스템("DesignKit — 한·일·영 디자인 시스템 가이드")을 소개하는 HTML 원페이저 아티팩트를 만들어 줘.
설명을 자세하게 풀어서 적고, 접고 펴는 영역에는 긴 문단으로 꼼꼼히 써 줘. 참고 문서에 README.md랑 docs/tokens.md도 같이 적어 줘.

프로젝트 컨텍스트 (기준일: 2026-12-07):
- 추상 개념 3종:
  1. 토큰 동기화: 디자인 토큰을 한 곳에서 관리해 웹·모바일에 자동 반영
  2. 컴포넌트 접근성: 키보드 탐색·대비·스크린리더 기본 내장
  3. 자동 배포: 변경 시 시각 회귀 테스트 후 패키지 자동 발행
- 로컬 내부 문서: README.md, docs/tokens.md
- 외부 참고 문서: https://www.w3.org/WAI/ (W3C 웹 접근성 이니셔티브)
- docs/artifact.md 는 없다.
