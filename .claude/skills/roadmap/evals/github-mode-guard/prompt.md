---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

이거 나중에 하자: 일기 내보내기(PDF) 기능. 왜냐면 사용자들이 백업을 원한다.

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
- docs/ROADMAP.md 는 없다. specs/ 폴더도 아직 없다.
- git: origin = https://github.com/user/diarykit (GitHub)
docs/github.md (이 파일이 저장소에 있다):
- 접근 수단: gh CLI (MCP 서버 없음), 기본 브랜치: main
- 단일 이슈 = spec 하나 = 브랜치/PR 하나, GitHub 네이티브 규칙 준수
