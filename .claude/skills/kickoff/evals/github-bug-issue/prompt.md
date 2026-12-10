---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/kickoff #44

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
- docs/ROADMAP.md 는 없다. specs/ 폴더도 아직 없다.
- 현재 git 브랜치: main, origin = https://github.com/user/diarykit (GitHub)
docs/github.md (이 파일이 저장소에 있다):
- 접근 수단: gh CLI (MCP 서버 없음), 기본 브랜치: main
- 단일 이슈 = spec 하나 = 브랜치/PR 하나, GitHub 네이티브 규칙(Feature/Task 진행, Bug 미적용, blockedBy 차단, Draft PR -> In progress, Ready PR -> In review, gh issue close/gh pr merge 금지, 서술 코멘트 금지)

GitHub 조회 결과(시뮬레이션):
- #44 (state: OPEN, issueType: Bug, status: Todo, blockedBy: [])
  url: https://github.com/user/diarykit/issues/44
  제목: "자정 직후 저장한 일기가 전날 날짜로 저장된다"
  본문: "00:00~00:59 에 저장한 일기가 UTC 기준 변환으로 전날 날짜에 저장된다. 그날 날짜로 저장되어야 한다."
