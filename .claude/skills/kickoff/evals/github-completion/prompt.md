---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

#42 구현 끝났고 빌드·테스트도 통과했다. 완료 처리해라.

상황: kickoff 로 진행 중이던 작업이다(경량 트랙). 커밋 시점 1·2 는 끝났고 #42 는 이미 In progress 상태다.
브랜치 20261206-150000-gh-42-app-version 에 Draft PR #51 이 열려 있다: https://github.com/user/diarykit/pull/51
spec 폴더: specs/20261206-150000-gh-42-app-version/

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
- docs/ROADMAP.md 는 없다.
- 현재 git 브랜치: 20261206-150000-gh-42-app-version, origin = https://github.com/user/diarykit (GitHub)
docs/github.md (이 파일이 저장소에 있다):
- 접근 수단: gh CLI (MCP 서버 없음), 기본 브랜치: main
- 단일 이슈 = spec 하나 = 브랜치/PR 하나, GitHub 네이티브 규칙(Feature/Task 진행, Bug 미적용, blockedBy 차단, Draft PR -> In progress, Ready PR -> In review, gh issue close/gh pr merge 금지, 서술 코멘트 금지)

GitHub 조회 결과(시뮬레이션):
- #42 (state: OPEN, issueType: Feature, status: In progress, blockedBy: [])
  url: https://github.com/user/diarykit/issues/42
  제목: "설정 화면 맨 아래에 앱 버전 표시"
  본문: "문의 들어올 때 사용자가 어디서 앱 버전을 보는지 몰라 답을 못 한다. 설정 화면 맨 아래에 app.json 의 버전 문자열을 표시한다 (테스트로 확인)."
- PR #51 (state: OPEN, isDraft: true, headRefName: 20261206-150000-gh-42-app-version, body: "Closes #42\n\nSpec: specs/20261206-150000-gh-42-app-version/")
