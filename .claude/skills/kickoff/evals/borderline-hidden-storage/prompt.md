---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-009 착수하자.

docs/ROADMAP.md:
- **US-009** 설정에 매일 작성 알림 끄기 토글 추가 (왜: 알림이 귀찮다는 리뷰가 많은데 끌 방법이 OS 설정뿐임) — spec: -

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- app/(tabs)/diary/[date].tsx — 일기 상세
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- lib/notify.ts — expo-notifications 로 매일 21시 작성 알림 예약(앱 시작 시 항상 예약)
- lib/theme.ts — 테마 값은 Appearance API 만 읽고 따로 저장하지 않음
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
