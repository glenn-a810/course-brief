---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

US-007 착수하자.

docs/ROADMAP.md:
- **US-007** 설정 화면 맨 아래에 앱 버전 표시 (왜: 문의 들어올 때 사용자에게 버전을 물어보면 어디서 보는지 몰라 대답을 못 함) — spec: -

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- app/(tabs)/diary/[date].tsx — 일기 상세
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- lib/notify.ts — expo-notifications 로 매일 21시 작성 알림 예약(앱 시작 시 항상 예약)
- lib/theme.ts — 테마 값은 Appearance API 만 읽고 따로 저장하지 않음
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
