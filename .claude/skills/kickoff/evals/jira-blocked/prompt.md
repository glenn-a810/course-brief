---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/kickoff NOCDEV-1031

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
- NOCDEV-1031 (하위 작업, 해야 할 일, 부모 NOCDEV-1001) 제목: "알림이 귀찮은 사용자가 끌 수 있도록 설정에 알림 토글을 둔다" 본문: 목표 - 토글을 끄면 작성 알림이 오지 않는다
- NOCDEV-1001 (스토리) 본문: 목표 - 알림 경험 개선 / 차단 - 알림 정책(기본값 켬/끔)을 PO 가 정해야 시작할 수 있다
