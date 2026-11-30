/**
 * 숫자·날짜·시간·전화번호처럼 **한 덩어리로 읽혀야 하는 값**을 줄바꿈에서 지킨다.
 *
 * 왜 필요한가
 *  - CSS 의 `word-break: keep-all` 은 한글 어절을 지켜 주지만, `-`, `~`, `:` 같은 기호는
 *    브라우저가 정상적인 줄바꿈 지점으로 본다. 그래서 좁은 칸에서
 *    `2026-12-28~2027-01-14` 가 `2026-` / `12-28~2027-01-14` 처럼 끊기고,
 *    `5,615 m` 의 값과 단위가 서로 다른 줄로 갈라진다.
 *  - 값마다 마크업을 손보지 않아도 되도록, 렌더된 텍스트 노드에서 해당 값만 찾아
 *    `.nb`(no-break) 로 감싼다. 값 자체는 그대로 두므로 복사·검색·스크린리더 읽기는 같다.
 *
 * 좁은 칸에서 넘치지 않게 (overflow)
 *  - `.nb` 는 `white-space: nowrap` 이라 값이 칸보다 넓으면 줄바꿈 대신 카드·타일 경계를
 *    뚫고 나간다(좁은 2열 타일의 `레스토랑(064-793-9182)`, 폭 104px KPI 의 `5,892 m`).
 *  - 그래서 값 **안에서도 넘칠 때만** 끊어도 되는 지점에는 `<wbr>` 을 둔다.
 *    `<wbr>` 은 그 줄에 값이 다 들어갈 때는 아무 일도 하지 않고, 정말 안 들어갈 때만
 *    그 자리에서 줄을 바꾼다 — 평소의 `5,615 m`·`064-793-9182` 는 한 덩어리로 남는다.
 *    · 전화번호: `064-` / `793-` / `9182` (하이픈 뒤)
 *    · 값+단위: `5,892 ` / `m` (숫자와 단위 사이 — 단위만 다음 줄로)
 *    · 긴 묶음 숫자: `1,234,` / `567` (쉼표 뒤)
 *    · 여는 괄호 앞: `레스토랑` / `(064-793-9182)`
 *    · 가운뎃점 뒤: `사우나·` / `락카`
 *  - 날짜(`2026-12-28`)·시각(`09:00`)·연월(`2026-06`)은 값이 짧고, 끊기면 읽기 나빠지므로
 *    여전히 통째로 묶는다(PR #1 의 의도 유지).
 *
 * 동작
 *  - 문서 전체를 한 번 훑고, 이후 DOM 이 바뀔 때(MutationObserver) 새로 들어온 노드만 훑는다.
 *  - `.nb` 안쪽·`<pre>`·코드 블록·입력 요소는 건드리지 않는다(줄바꿈이 곧 내용인 곳).
 */

/** 값 + 단위에서 '단위'로 보는 꼬리표. ATOMIC 과 atomicParts 가 함께 쓴다. */
const UNIT = String.raw`(?:km|m|yds|yd|만원|원|홀|곳|건|명|개월|시간|분|일|주|회|타임|팀|인|평|㎡|%|％|점|대|실|부|円|泊|個|件|台)`;

/** 한 덩어리로 묶을 값의 패턴. 기간·시각·전화번호를 먼저, 그다음 값+단위·묶음 숫자 순. */
const ATOMIC = new RegExp(
  [
    // 날짜: 2026-12-28, 2026.11.30 (기간은 "~" 에서 줄이 바뀌어도 읽히므로 날짜 단위로 묶는다)
    String.raw`\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}`,
    // 전화번호: 1899-1888, 064-746-3391, 02-1234-5678
    String.raw`\d{2,4}-\d{3,4}-\d{4}`,
    String.raw`\d{3,4}-\d{4}`,
    // 연·월: 2026-06, 2025.12 (뒤에 일자가 이어지는 경우는 위의 날짜가 먼저 먹는다)
    String.raw`\d{4}[.\-/]\d{1,2}(?![\d]|[.\-/]\d)`,
    // 월-일: 01-25, 12-06
    String.raw`\d{1,2}-\d{1,2}`,
    // 시각: 09:00, 18:30
    String.raw`\d{1,2}:\d{2}`,
    // 값 + 단위: 5,615m · 6,141yd · 18홀 · 40,000원 · 2인 · 3시간 · 5분 · 1부 · 4時間20分 · 10％
    String.raw`\d[\d,]*(?:\.\d+)?\s?` + UNIT,
    // 묶음 숫자·소수: 5,615 · 4.4 · 1520 (주소지 번지처럼 두 자리 이상 숫자)
    String.raw`\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d{2,}`,
  ].join("|"),
  "g",
);

/** 줄바꿈을 막으면 안 되는 값이 하나라도 있는지 빠르게 확인하는 용도(전역 플래그 없음). */
const HAS_ATOMIC = new RegExp(ATOMIC.source);

/** 값은 아니지만 끊을 곳이 필요한 글자(괄호·가운뎃점) */
const SOFT_TEXT = /[(·ㆍ]/;

/** 값을 감싸지 않는 영역 — 줄바꿈 자체가 내용인 곳과 이미 감싼 곳. */
const SKIP = ".nb, .nb-run, pre, code, script, style, textarea, select, option";

const PHONE = /^\d{2,4}-\d{3,4}-\d{4}$/;
const VALUE_UNIT = new RegExp(String.raw`^(\d[\d,]*(?:\.\d+)?\s?)(${UNIT})$`);
const COMMA_GROUPS = /^\d{1,3}(?:,\d{3})+(?:\.\d+)?$/;

/**
 * 한 값을 '넘칠 때만 끊어도 되는' 조각으로 나눈다.
 * 조각 사이에는 `<wbr>` 이 들어가므로, 다 들어가면 한 덩어리로, 안 들어가면 가장 자연스러운
 * 자리에서 줄이 바뀐다.
 */
function atomicParts(token: string): string[] {
  // 전화번호는 하이픈 뒤에서 끊어도 지역번호·국번 단위로 읽힌다
  if (PHONE.test(token)) {
    const groups = token.split("-");
    return groups.map((g, i) => (i < groups.length - 1 ? `${g}-` : g));
  }
  // 값과 단위가 띄어 쓴 값(`5,615 m`) — 단위가 한 낱말이므로 단위만 다음 줄로 떨어지게 한다
  const vu = token.match(VALUE_UNIT);
  if (vu && /\s$/.test(vu[1])) return [vu[1], vu[2]];
  // 붙여 쓴 단위(`185m²`·`3시간`)는 두 글자짜리라 쪼개면 읽기 나쁘다 — 통째로 둔다.
  // 다만 자릿수가 긴 수(`1,234,567원`)는 쉼표 뒤에서 끊어도 자릿수가 읽힌다.
  const number = vu ? vu[1].trim() : token;
  const unit = vu ? vu[2] : "";
  if (COMMA_GROUPS.test(number) && (number.match(/,/g) ?? []).length >= 2) {
    const groups = number.split(",");
    const parts = groups.map((g, i) => (i < groups.length - 1 ? `${g},` : g));
    parts[parts.length - 1] += unit;
    return parts;
  }
  return [token];
}

/** 값을 조각별 `.nb` 로 감싸고 조각 사이에 wbr 을 둔 프래그먼트. */
function atomicFragment(token: string, breakable: boolean): DocumentFragment {
  const frag = document.createDocumentFragment();
  const parts = breakable ? atomicParts(token) : [token];
  parts.forEach((part, i) => {
    if (i > 0) frag.append(document.createElement("wbr"));
    const span = document.createElement("span");
    span.className = "nb";
    span.textContent = part;
    frag.append(span);
  });
  return frag;
}

/**
 * 값이 아닌 글자에서 '넘칠 때만' 쓸 줄바꿈 지점을 넣는다.
 *  - 여는 괄호 앞: `레스토랑` / `(064-793-9182)` — 괄호로 시작하는 줄은 피한다
 *  - 가운뎃점 뒤: `사우나·` / `락카` — 나열 구분자라 끊어도 읽힌다
 */
function textFragment(text: string, breakable: boolean): Node {
  if (!breakable) return document.createTextNode(text);
  const frag = document.createDocumentFragment();
  let buf = "";
  const flush = (): void => {
    if (buf) {
      frag.append(document.createTextNode(buf));
      buf = "";
    }
  };
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch === "(" && i > 0 && !/[\s(]/.test(text[i - 1])) {
      flush();
      frag.append(document.createElement("wbr"));
    }
    buf += ch;
    if ((ch === "·" || ch === "ㆍ") && i + 1 < text.length && !/\s/.test(text[i + 1])) {
      flush();
      frag.append(document.createElement("wbr"));
    }
  }
  flush();
  return frag;
}

/* flex 칩에서 맨 텍스트는 '익명 flex 아이템'이 되는데, 이때 min-content 가 문장 폭까지
 * 커져 좁은 칸이 밀려난다. 텍스트 전체를 한 요소로 묶으면 문장이 정상적으로 접힌다.
 * 이 래퍼는 글자 스타일을 그대로 물려받아야 하므로 `.nb`(nowrap) 를 붙이지 않고 이름만
 * 두어, `부모 > span` 같은 선택자가 래퍼를 단위·라벨로 오인하지 않게 한다. */
function commit(node: Text, parent: Element, frag: DocumentFragment): void {
  const display = getComputedStyle(parent).display;
  if (display === "flex" || display === "inline-flex") {
    const run = document.createElement("span");
    run.className = "nb-run";
    run.append(frag);
    node.replaceWith(run);
    return;
  }
  node.replaceWith(frag);
}

function wrapText(node: Text): void {
  const parent = node.parentElement;
  if (!parent || parent.closest(SKIP)) return;
  const text = node.nodeValue ?? "";
  if (!text) return;

  // 한 줄 고정(nowrap) 칸에서는 wbr 이 한 줄을 깨므로 값 안쪽에도 넣지 않는다
  const breakable = !getComputedStyle(parent).whiteSpace.includes("nowrap");

  if (!HAS_ATOMIC.test(text)) {
    // 숫자·날짜 값은 없어도 좁은 칸에서는 괄호·가운뎃점에서 끊을 곳이 필요하다
    // (`Zoysiagrass(한국잔디)`·`사우나·락카`). 실제로 끊을 곳이 생길 때만 DOM 을 바꾼다.
    if (!breakable || !SOFT_TEXT.test(text)) return;
    const plain = textFragment(text, true);
    if (!(plain instanceof DocumentFragment) || !plain.querySelector("wbr")) return;
    commit(node, parent, plain);
    return;
  }

  ATOMIC.lastIndex = 0;
  const frag = document.createDocumentFragment();
  let last = 0;
  let found = false;
  for (let m = ATOMIC.exec(text); m !== null; m = ATOMIC.exec(text)) {
    const token = m[0];
    if (!token.trim()) continue;
    found = true;
    if (m.index > last) frag.append(textFragment(text.slice(last, m.index), breakable));
    frag.append(atomicFragment(token, breakable));
    last = m.index + token.length;
  }
  ATOMIC.lastIndex = 0;
  if (!found) return;
  if (last < text.length) frag.append(textFragment(text.slice(last), breakable));

  // 기간 구분자(~) 앞뒤는 브라우저가 줄바꿈 지점으로 보지 않는다. 아주 좁은 칸에서도
  // 값이 칸을 밀어내지 않도록 구분자 뒤에만 끊을 곳(wbr)을 넣어 준다.
  // 한 줄 고정(nowrap) 칸에서는 wbr 이 한 줄을 깨므로 넣지 않는다.
  if (breakable) {
    for (const child of [...frag.childNodes]) {
      if (child.nodeType === Node.TEXT_NODE && /^[~∼–—]$/.test((child.nodeValue ?? "").trim())) {
        child.after(document.createElement("wbr"));
      }
    }
  }

  commit(node, parent, frag);
}

function wrapSubtree(root: Node): void {
  if (root.nodeType === Node.TEXT_NODE) {
    wrapText(root as Text);
    return;
  }
  if (!(root instanceof Element)) return;
  if (root.matches(SKIP) || root.closest(SKIP)) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const texts: Text[] = [];
  while (walker.nextNode()) texts.push(walker.currentNode as Text);
  for (const text of texts) wrapText(text);
}

let started = false;

/** 앱 부팅 때 한 번 호출한다. 이후 화면이 다시 그려져도 계속 지켜본다. */
export function initTypographyGuard(): void {
  if (started || typeof document === "undefined" || !document.body) return;
  started = true;

  // 첫 화면(프리렌더된 상세 포함)은 즉시 한 번 정리
  wrapSubtree(document.body);

  const observer = new MutationObserver((records) => {
    for (const record of records) {
      if (record.type === "characterData") {
        wrapText(record.target as Text);
        continue;
      }
      for (const node of record.addedNodes) wrapSubtree(node);
    }
  });
  observer.observe(document.body, { childList: true, subtree: true, characterData: true });
}
