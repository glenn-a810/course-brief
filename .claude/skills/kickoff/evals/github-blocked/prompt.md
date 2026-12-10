---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/kickoff #43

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
- #43 (state: OPEN, issueType: Feature, status: Todo, blockedBy: [{"number": 40, "title": "알림 정책(기본값 켬/끔) 결정", "state": "OPEN"}])
  url: https://github.com/user/diarykit/issues/43
  제목: "설정에 작성 알림 토글 추가"
  본문: "알림이 귀찮은 사용자가 끌 수 있도록 설정에 알림 토글을 둔다. 토글을 끄면 작성 알림이 오지 않는다."
