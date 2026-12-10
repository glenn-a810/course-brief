# Artifact Common Style Guide

`.claude/skills/humanizer/evals/sample-stack-artifact/input.html` 을 기준선으로 삼는 자급자족 단일 HTML 스타일 레퍼런스다.

## 1. `<head>` 기본 구성

```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>문서 제목</title>
<!-- 호스트 전용 메타태그(예: claude:viewport-fit-sides)는 docs/artifact.md 가 지정할 때만 추가한다. -->
<style>
  /* 아래 토큰과 컴포넌트 CSS를 인라인으로 둔다 */
</style>
</head>
```

## 2. CSS 변수 및 필수 미디어 쿼리

```css
:root {
  --bg: #fcfcfc;
  --canvas: oklch(0.97 0 0);
  --hl: oklch(0.962 0.018 272.314);
  --line: oklch(0.922 0 0);
  --line-strong: oklch(0.87 0 0);
  --fg: oklch(0.371 0 0);
  --fg-strong: oklch(0.205 0 0);
  --muted: oklch(0.556 0 0);
  --primary: oklch(0.585 0.233 277.117);
  --ok: #10b981;
  --warn: #f59e0b;
  --danger: #dc2626;
  --off: oklch(0.87 0 0);
  --sans: "Pretendard JP Variable", "Pretendard JP", "Pretendard Variable", "Pretendard", -apple-system, "Apple SD Gothic Neo", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans KR", "Noto Sans JP", "Malgun Gothic", "Yu Gothic UI", "Meiryo", system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: oklch(0.21 0.006 285.885);
    --canvas: oklch(0.141 0.005 285.823);
    --hl: oklch(0.257 0.09 281.288);
    --line: oklch(0.274 0.006 286.033);
    --line-strong: oklch(0.37 0.013 285.805);
    --fg: oklch(0.92 0.004 286.32);
    --fg-strong: #ffffff;
    --muted: oklch(0.705 0.015 286.067);
    --primary: oklch(0.673 0.182 276.935);
    --ok: #34d399;
    --warn: #fbbf24;
    --danger: #f87171;
    --off: oklch(0.37 0.013 285.805);
    color-scheme: dark;
  }
}

:root[data-theme="dark"] {
  --bg: oklch(0.21 0.006 285.885);
  --canvas: oklch(0.141 0.005 285.823);
  --hl: oklch(0.257 0.09 281.288);
  --line: oklch(0.274 0.006 286.033);
  --line-strong: oklch(0.37 0.013 285.805);
  --fg: oklch(0.92 0.004 286.32);
  --fg-strong: #ffffff;
  --muted: oklch(0.705 0.015 286.067);
  --primary: oklch(0.673 0.182 276.935);
  --ok: #34d399;
  --warn: #fbbf24;
  --danger: #f87171;
  --off: oklch(0.37 0.013 285.805);
  color-scheme: dark;
}

* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font-family: var(--sans);
  font-size: 15px;
  line-height: 1.55;
  word-break: keep-all;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
}
main { max-width: 1040px; margin: 0 auto; padding-block: 48px 72px; display: grid; gap: 56px; }
h1, h2 { color: var(--fg-strong); text-wrap: balance; word-break: keep-all; margin: 0; letter-spacing: -0.02em; }
h1 { font-size: clamp(28px, 5vw, 42px); line-height: 1.15; }
h2 { font-size: 22px; line-height: 1.3; }
code, .mono { font-family: var(--mono); font-size: 0.86em; }

@media (max-width: 860px) {
  .grid-4, .grid-5, .split { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  .grid-3 { grid-template-columns: minmax(0, 1fr); }
}

@media (max-width: 520px) {
  .grid-4, .grid-5, .split { grid-template-columns: minmax(0, 1fr); }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

@keyframes detailsIn {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}
details[open] > *:not(summary) {
  animation: detailsIn 200ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media print {
  body { background: #ffffff; color: #111111; }
  section { opacity: 1 !important; transform: none !important; }
  main { padding-block: 16px; gap: 28px; }
  details { break-inside: avoid; }
  details > *:not(summary) { display: block !important; }
}
```

## 3. 권장 시각 블록 패턴

- **Hero:** `.eyebrow` + `h1`(결론 한 줄) + `.lead` + 상태 배너/핵심 지표 스트립
- **흐름도(`.flow`):** CSS Grid 가로 단계 카드 + `.step + .step::before` 화살표(`→`)
- **비교 카드 / 트레이드오프 표:** 추천안 강조(`.hl` 배경 + 테두리) + 핵심 리스크 겉면 노출
- **상태 매트릭스:** `.dot.ok`, `.dot.warn`, `.dot.off` 신호등 표 + `.legend`
- **큰 지표 숫자:** `font-variant-numeric: tabular-nums` 적용
- **접고 펴기(`<details>`):** 네이티브 `<details><summary>구체적 질문/주제</summary>...</details>` (중첩 금지)
- **하단 출처(`<footer>`):** 데이터 조회 기준일 및 원본 이슈·PR·커밋 링크 격리
