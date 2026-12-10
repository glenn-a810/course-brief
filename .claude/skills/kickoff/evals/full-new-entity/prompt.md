---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-008 착수하자.

docs/ROADMAP.md:
- **US-008** 일기에 태그를 달고 태그로 모아보기 (왜: 지난 일기에서 특정 주제를 다시 찾기가 너무 어려움) — spec: -

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- app/(tabs)/diary/[date].tsx — 일기 상세
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- lib/notify.ts — expo-notifications 로 매일 21시 작성 알림 예약(앱 시작 시 항상 예약)
- lib/theme.ts — 테마 값은 Appearance API 만 읽고 따로 저장하지 않음
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
