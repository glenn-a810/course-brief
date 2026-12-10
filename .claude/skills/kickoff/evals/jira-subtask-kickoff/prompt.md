---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/kickoff NOCDEV-1030

프로젝트 컨텍스트: Expo(React Native) + TypeScript 일기 앱 diarykit. 주요 파일:
- app/(tabs)/settings.tsx — 설정 화면(테마 토글, 문의하기 행)
- lib/db.ts — expo-sqlite, 테이블 diary(id, date, body, created_at)
- app.json — expo.version "1.4.2", expo-constants 설치됨
- __tests__/ — jest + @testing-library/react-native
- docs/ROADMAP.md 는 없다. specs/ 폴더도 아직 없다.
- git: origin = https://gitlab.example.com/team/diarykit (GitLab)
docs/jira.md (이 파일이 저장소에 있다):
- 사이트 호스트 nx-tech.atlassian.net, 접근 수단 nk-jira MCP, 프로젝트 키 NOCDEV, 담당자 accountId 70121:abc
- 이슈 타입: 10004 스토리 / 10006 하위 작업(subtask) / 10007 버그 / 10000 에픽
- 착수 상태: 진행 중 / 종료 상태: 검토 중 / 완료 상태로는 에이전트가 전이하지 않음
- 역할 목록: 앱 개발자, 앱 사용자

Jira 조회 결과(시뮬레이션):
- NOCDEV-1030 (하위 작업, 상태 해야 할 일, 부모 NOCDEV-1000) 제목: "문의할 때 사용자가 버전을 바로 답할 수 있도록 설정 화면에 앱 버전을 보여준다"
  본문: 목표 - 설정 화면 맨 아래에 app.json 의 버전 문자열이 보인다 (테스트로 확인) / 참조 - 없음
- NOCDEV-1000 (스토리, 진행 중) 제목: "앱 사용자로서 문의 응대가 빨라지도록 앱 정보 확인 경로를 만든다" 본문: 목표 - 사용자가 앱 안에서 버전·문의처를 찾는다 / 참조 - 없음
- 전이 목록(NOCDEV-1030): 31 진행 중 / 41 완료 / 51 검토 중 / 61 해야 할 일
