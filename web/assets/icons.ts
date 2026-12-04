/**
 * 인라인 SVG 아이콘 — 런타임 의존성 없는 24×24 세트.
 *
 * 두 가지로 쓴다.
 * - `icon()`      : 선(stroke)만 있는 유틸리티 아이콘 — 화살표·닫기·검색처럼 문장 안에 붙는 것.
 * - `iconDuo()`   : 2-톤(소프트 채움 + 선) 아이콘 — 목록 카드 태그·섹션 헤더·타일처럼
 *                   정보의 성격을 색으로 먼저 읽히게 하는 자리.
 * - `iconTile()`  : 토스풍 파스텔 스쿼클 서피스 위에 2-톤 아이콘을 얹은 배지.
 *
 * 모두 `currentColor` 로 그려 색은 CSS 가 정한다(라이트/다크 자동 대응).
 * 장식 아이콘이므로 항상 `aria-hidden="true"` + `focusable="false"` 로 내보내고,
 * 의미는 옆의 텍스트가 전달한다.
 */
import { t } from "./i18n.js";
import { esc } from "./util.js";

export type IconName =
  | "search"
  | "close"
  | "filter"
  | "chevron"
  | "arrow-right"
  | "arrow-left"
  | "phone"
  | "globe"
  | "pin"
  | "flag"
  | "cart"
  | "person"
  | "users"
  | "moon"
  | "sun"
  | "contrast"
  | "steam"
  | "bed"
  | "bus"
  | "gauge"
  | "clock"
  | "shirt"
  | "locker"
  | "ruler"
  | "grass"
  | "calendar"
  | "check"
  | "info"
  | "alert"
  | "star"
  | "external"
  | "copy"
  | "refresh"
  | "sort"
  | "sparkle"
  | "building"
  | "parking"
  | "bolt"
  | "menu"
  | "ball"
  | "bell"
  | "food"
  | "card"
  | "bag"
  | "chart"
  | "golf"
  | "checklist"
  | "printer";

/** 파스텔 서피스 + 아이콘 색 조합 */
export type IconTone = "blue" | "green" | "orange" | "red" | "purple" | "teal" | "yellow" | "grey";

const PATHS: Record<IconName, string> = {
  search: '<circle cx="11" cy="11" r="6.6"/><path d="M16 16l4.4 4.4"/>',
  close: '<path d="M6.4 6.4l11.2 11.2M17.6 6.4L6.4 17.6"/>',
  filter: '<path d="M4 7h16M7.5 12h9M10.5 17h3"/>',
  chevron: '<path d="M6.5 9.5l5.5 5.5 5.5-5.5"/>',
  "arrow-right": '<path d="M4.5 12h14M13 6.5l5.5 5.5-5.5 5.5"/>',
  "arrow-left": '<path d="M19.5 12h-14M11 17.5L5.5 12 11 6.5"/>',
  phone: '<path d="M6.2 3.6h3l1.5 3.8-2 1.4a12 12 0 0 0 6.5 6.5l1.4-2 3.8 1.5v3a2 2 0 0 1-2.2 2A16.6 16.6 0 0 1 4.2 5.8a2 2 0 0 1 2-2.2z"/>',
  globe: '<circle cx="12" cy="12" r="8.6"/><path d="M3.6 12h16.8M12 3.4c2.3 2.4 3.4 5.4 3.4 8.6s-1.1 6.2-3.4 8.6c-2.3-2.4-3.4-5.4-3.4-8.6S9.7 5.8 12 3.4z"/>',
  pin: '<path d="M12 21.2c4.2-4.3 6.4-7.6 6.4-10.6a6.4 6.4 0 1 0-12.8 0c0 3 2.2 6.3 6.4 10.6z"/><circle cx="12" cy="10.2" r="2.3"/>',
  flag: '<path d="M6.6 21V3.6M6.6 4.4h10.2l-1.8 3.4h2.6l-1.8 3.4H6.6"/>',
  cart: '<path d="M3.5 5.5h2.2l1.1 8.2h9.6l1.9-6.3H6.4"/><circle cx="8.6" cy="18.2" r="1.6"/><circle cx="15.4" cy="18.2" r="1.6"/>',
  person: '<circle cx="12" cy="8" r="3.6"/><path d="M4.8 20.2c0-3.6 3.2-6 7.2-6s7.2 2.4 7.2 6"/>',
  users: '<circle cx="9" cy="8.4" r="3.1"/><path d="M2.8 19.6c0-3.2 2.8-5.3 6.2-5.3s6.2 2.1 6.2 5.3"/><path d="M16 6.2a3 3 0 0 1 0 5.8M17.4 14.7c2.2.5 3.8 2.2 3.8 4.9"/>',
  moon: '<path d="M20.2 14.8A8.6 8.6 0 0 1 9.2 3.8 8.6 8.6 0 1 0 20.2 14.8z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.8v2.1M12 19.1v2.1M2.8 12h2.1M19.1 12h2.1M5.5 5.5l1.5 1.5M17 17l1.5 1.5M18.5 5.5L17 7M7 17l-1.5 1.5"/>',
  contrast: '<circle cx="12" cy="12" r="8.6"/><path d="M12 3.4a8.6 8.6 0 0 1 0 17.2z" fill="currentColor" stroke="none"/>',
  steam: '<path d="M4.5 18.5h15M6.4 15c1.2-1.9 2.7-1.9 3.9 0s2.7 1.9 3.9 0 2.7-1.9 3.9 0"/><path d="M8.4 6.2c-1.3 1.3 1.3 2.3 0 3.6M12.4 5.6c-1.3 1.3 1.3 2.3 0 3.6M16.4 6.2c-1.3 1.3 1.3 2.3 0 3.6"/>',
  bed: '<path d="M3.4 19v-8.2h13a4 4 0 0 1 4 4V19M3.4 14.6h17M6.8 10.8V8.2h5.4v2.6"/><path d="M3.4 19v1.6M20.4 19v1.6"/>',
  bus: '<rect x="4.4" y="4.4" width="15.2" height="12.4" rx="2"/><path d="M4.4 11h15.2M8 4.4v6.6M16 4.4v6.6"/><circle cx="8.2" cy="19.2" r="1.4"/><circle cx="15.8" cy="19.2" r="1.4"/>',
  gauge: '<path d="M4.2 17.8a8.8 8.8 0 1 1 15.6 0"/><path d="M12 17.8l3.8-5.2"/><circle cx="12" cy="17.8" r="1.4"/>',
  clock: '<circle cx="12" cy="12" r="8.6"/><path d="M12 7.2V12l3.2 2"/>',
  shirt: '<path d="M8.6 3.8L5 5.6l-1.6 4 2.6 1.2V20h12v-9.2l2.6-1.2-1.6-4-3.6-1.8-1.2 2.4h-4.4z"/>',
  locker: '<rect x="4.6" y="3.6" width="6.2" height="16.8" rx="1.2"/><rect x="13.2" y="3.6" width="6.2" height="16.8" rx="1.2"/><path d="M8.4 10.8v2.4M15.4 10.8v2.4"/>',
  ruler: '<path d="M3.2 15.6l12.4-12.4 4.8 4.8L8 20.4z"/><path d="M7 11.8l1.9 1.9M10 8.8l1.9 1.9M13 5.8l1.9 1.9"/>',
  grass: '<path d="M4 20c0-5 2.2-8.6 5.4-10.4C9 13 9.4 16.4 9.4 20M12 20c0-6 2-10.6 5.6-13.2-.4 4.4-.4 8.8-.4 13.2M15.6 20c0-4.6 1-8 2.6-10.2.4 3.4.6 6.8.6 10.2"/>',
  calendar: '<rect x="3.8" y="5.4" width="16.4" height="15" rx="2.2"/><path d="M3.8 10h16.4M8.4 3.4v3.6M15.6 3.4v3.6"/>',
  check: '<path d="M5 12.6l4.6 4.6L19 6.6"/>',
  info: '<circle cx="12" cy="12" r="8.6"/><path d="M12 10.8V17M12 7.4v.6"/>',
  alert: '<path d="M12 3.8L21 20H3z"/><path d="M12 9.4v4.8M12 17.2v.6"/>',
  star: '<path d="M12 3.6l2.7 5.6 6.1.8-4.5 4.2 1.2 6-5.5-3-5.5 3 1.2-6L3.2 10l6.1-.8z"/>',
  external: '<path d="M13.6 4.4H20v6.4M20 4.4L11 13.4"/><path d="M18.4 14v5.2a1.4 1.4 0 0 1-1.4 1.4H5.8a1.4 1.4 0 0 1-1.4-1.4V8a1.4 1.4 0 0 1 1.4-1.4H11"/>',
  copy: '<rect x="8.6" y="8.6" width="11.8" height="11.8" rx="2.2"/><path d="M15.4 5.6a2 2 0 0 0-2-2H5.6a2 2 0 0 0-2 2v7.8a2 2 0 0 0 2 2"/>',
  refresh: '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 4.2V10h-5.6"/>',
  sort: '<path d="M8 5v14M4.8 15.2L8 18.4l3.2-3.2M16 19V5M12.8 8.8L16 5.6l3.2 3.2"/>',
  sparkle: '<path d="M12 3.4l1.9 5.3 5.3 1.9-5.3 1.9L12 17.8l-1.9-5.3L4.8 10.6l5.3-1.9z"/>',
  building: '<rect x="4.4" y="3.8" width="15.2" height="16.4" rx="1.8"/><path d="M8.4 8h2M13.6 8h2M8.4 12h2M13.6 12h2M9.6 20.2v-4h4.8v4"/>',
  parking: '<rect x="3.8" y="3.8" width="16.4" height="16.4" rx="3"/><path d="M9.8 16.6V7.4h3.1a2.8 2.8 0 0 1 0 5.6H9.8"/>',
  bolt: '<path d="M13.4 2.8L5.6 13.4h5.4l-.8 7.8 7.8-10.6h-5.4z"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  ball: '<circle cx="12" cy="12" r="8.6"/><path d="M8.4 6.6l1.4 2.2M15.4 6.6l-1.4 2.2M6.6 12h2.4M15 12h2.4M9.4 18l1.2-2M14.6 18l-1.2-2"/>',
  bell: '<path d="M6.4 10.2a5.6 5.6 0 0 1 11.2 0c0 3.1.9 4.6 1.7 5.5.4.5 0 1.3-.7 1.3H5.4c-.7 0-1.1-.8-.7-1.3.8-.9 1.7-2.4 1.7-5.5z"/><path d="M10.2 20.2a2 2 0 0 0 3.6 0"/>',
  food: '<path d="M7 3.6v7.2M4.6 3.6v4.2a2.4 2.4 0 0 0 4.8 0V3.6M7 10.8V20.4"/><path d="M16.6 3.6c1.8 0 2.8 2.2 2.8 5.2s-1 4.4-2.8 4.4-2.8-1.4-2.8-4.4 1-5.2 2.8-5.2zM16.6 13.2v7.2"/>',
  card: '<rect x="2.8" y="5.2" width="18.4" height="13.6" rx="2.8"/><path d="M2.8 10h18.4M6.4 15h3.4"/>',
  bag: '<path d="M4.6 8.4h14.8l-1.1 10.2a2 2 0 0 1-2 1.8H7.7a2 2 0 0 1-2-1.8z"/><path d="M8.6 8.4V6.6a3.4 3.4 0 0 1 6.8 0v1.8M9.2 12.4h5.6"/>',
  golf: '<path d="M8 3.4v15.4"/><path d="M8 4.4l7.8 3.2L8 10.8z"/><path d="M4.4 20.6h9.4"/>',
  chart: '<path d="M4 20.2h16"/><rect x="5.6" y="11.4" width="3.2" height="6.4" rx="1"/><rect x="10.4" y="6.6" width="3.2" height="11.2" rx="1"/><rect x="15.2" y="9" width="3.2" height="8.8" rx="1"/>',
  // 준비 카드(체크리스트) — 접힌 종이가 아니라 "확인할 항목 목록"으로 읽히게 체크 표시를 넣는다
  checklist: '<rect x="4.8" y="4.6" width="14.4" height="15.8" rx="2.6"/><path d="M9.2 4.6V3.4h5.6v1.2"/><path d="M8.6 10.4l1.6 1.6 3-3.2"/><path d="M8.6 16.2h6.8"/>',
  // 인쇄 — 위 종이·프린터 몸체·아래 배출구를 나눠 그려 작은 크기에서도 프린터로 읽힌다
  printer: '<path d="M7 9.2V4.6h10v4.6"/><path d="M17 17.4h1.6a1.9 1.9 0 0 0 1.9-1.9v-4.3a1.9 1.9 0 0 0-1.9-1.9H5.4a1.9 1.9 0 0 0-1.9 1.9v4.3a1.9 1.9 0 0 0 1.9 1.9H7"/><rect x="7" y="14.2" width="10" height="5.6" rx="1.2"/>',
};

/**
 * 2-톤 아이콘의 소프트 채움 레이어. 아이콘의 일부를 같은 색 18% 로 채워
 * 선만 있는 아이콘보다 면이 생기게 한다(토스 앱의 소프트 2-톤 감각).
 */
const DUO_BACK: Partial<Record<IconName, string>> = {
  flag: '<path d="M6.6 4.4h10.2l-1.8 3.4h2.6l-1.8 3.4H6.6z" fill="currentColor" stroke="none" opacity=".18"/>',
  cart: '<path d="M3.5 5.5h2.2l1.1 8.2h9.6l1.9-6.3z" fill="currentColor" stroke="none" opacity=".18"/>',
  person: '<circle cx="12" cy="8" r="3.6" fill="currentColor" stroke="none" opacity=".18"/>',
  users: '<circle cx="9" cy="8.4" r="3.1" fill="currentColor" stroke="none" opacity=".18"/><circle cx="16.4" cy="8.6" r="2.4" fill="currentColor" stroke="none" opacity=".12"/>',
  moon: '<path d="M20.2 14.8A8.6 8.6 0 0 1 9.2 3.8 8.6 8.6 0 1 0 20.2 14.8z" fill="currentColor" stroke="none" opacity=".18"/>',
  steam: '<rect x="4.2" y="12.4" width="15.6" height="6.6" rx="3" fill="currentColor" stroke="none" opacity=".14"/>',
  bed: '<rect x="3.4" y="10.8" width="17" height="6.4" rx="1.6" fill="currentColor" stroke="none" opacity=".18"/>',
  bus: '<rect x="4.4" y="4.4" width="15.2" height="12.4" rx="2.6" fill="currentColor" stroke="none" opacity=".18"/>',
  clock: '<circle cx="12" cy="12" r="8.6" fill="currentColor" stroke="none" opacity=".14"/>',
  shirt: '<path d="M8.6 3.8L5 5.6l-1.6 4 2.6 1.2V20h12v-9.2l2.6-1.2-1.6-4-3.6-1.8z" fill="currentColor" stroke="none" opacity=".18"/>',
  locker: '<rect x="4.6" y="3.6" width="6.2" height="16.8" rx="1.8" fill="currentColor" stroke="none" opacity=".18"/><rect x="13.2" y="3.6" width="6.2" height="16.8" rx="1.8" fill="currentColor" stroke="none" opacity=".1"/>',
  ruler: '<path d="M3.2 15.6l12.4-12.4 4.8 4.8L8 20.4z" fill="currentColor" stroke="none" opacity=".16"/>',
  grass: '<path d="M4 20c0-5 2.2-8.6 5.4-10.4C9 13 9.4 16.4 9.4 20z" fill="currentColor" stroke="none" opacity=".18"/><path d="M12 20c0-6 2-10.6 5.6-13.2-.4 4.4-.4 8.8-.4 13.2z" fill="currentColor" stroke="none" opacity=".12"/>',
  calendar: '<rect x="3.8" y="5.4" width="16.4" height="15" rx="2.2" fill="currentColor" stroke="none" opacity=".14"/>',
  star: '<path d="M12 3.6l2.7 5.6 6.1.8-4.5 4.2 1.2 6-5.5-3-5.5 3 1.2-6L3.2 10l6.1-.8z" fill="currentColor" stroke="none" opacity=".2"/>',
  alert: '<path d="M12 3.8L21 20H3z" fill="currentColor" stroke="none" opacity=".16"/>',
  info: '<circle cx="12" cy="12" r="8.6" fill="currentColor" stroke="none" opacity=".14"/>',
  bolt: '<path d="M13.4 2.8L5.6 13.4h5.4l-.8 7.8 7.8-10.6h-5.4z" fill="currentColor" stroke="none" opacity=".2"/>',
  building: '<rect x="4.4" y="3.8" width="15.2" height="16.4" rx="2.4" fill="currentColor" stroke="none" opacity=".16"/>',
  ball: '<circle cx="12" cy="12" r="8.6" fill="currentColor" stroke="none" opacity=".14"/>',
  pin: '<circle cx="12" cy="10.2" r="6.2" fill="currentColor" stroke="none" opacity=".16"/>',
  phone: '<path d="M6.2 3.6h3l1.5 3.8-2 1.4a12 12 0 0 0 6.5 6.5l1.4-2 3.8 1.5v3a2 2 0 0 1-2.2 2A16.6 16.6 0 0 1 4.2 5.8a2 2 0 0 1 2-2.2z" fill="currentColor" stroke="none" opacity=".16"/>',
  globe: '<circle cx="12" cy="12" r="8.6" fill="currentColor" stroke="none" opacity=".12"/>',
  checklist: '<rect x="4.8" y="4.6" width="14.4" height="15.8" rx="2.6" fill="currentColor" stroke="none" opacity=".14"/>',
  printer: '<rect x="7" y="14.2" width="10" height="5.6" rx="1.2" fill="currentColor" stroke="none" opacity=".16"/>',
  gauge: '<path d="M4.2 17.8a8.8 8.8 0 1 1 15.6 0z" fill="currentColor" stroke="none" opacity=".14"/>',
  sparkle: '<path d="M12 3.4l1.9 5.3 5.3 1.9-5.3 1.9L12 17.8l-1.9-5.3L4.8 10.6l5.3-1.9z" fill="currentColor" stroke="none" opacity=".18"/>',
  search: '<circle cx="11" cy="11" r="6.6" fill="currentColor" stroke="none" opacity=".14"/>',
  filter: '<rect x="4" y="6" width="16" height="2" rx="1" fill="currentColor" stroke="none" opacity=".16"/><rect x="7.5" y="11" width="9" height="2" rx="1" fill="currentColor" stroke="none" opacity=".16"/><rect x="10.5" y="16" width="3" height="2" rx="1" fill="currentColor" stroke="none" opacity=".16"/>',
  bell: '<path d="M6.4 10.2a5.6 5.6 0 0 1 11.2 0c0 3.1.9 4.6 1.7 5.5.4.5 0 1.3-.7 1.3H5.4c-.7 0-1.1-.8-.7-1.3.8-.9 1.7-2.4 1.7-5.5z" fill="currentColor" stroke="none" opacity=".18"/>',
  food: '<circle cx="7" cy="8.4" r="4.4" fill="currentColor" stroke="none" opacity=".14"/><circle cx="16.6" cy="8.4" r="3" fill="currentColor" stroke="none" opacity=".14"/>',
  card: '<rect x="2.8" y="5.2" width="18.4" height="13.6" rx="2.8" fill="currentColor" stroke="none" opacity=".14"/>',
  bag: '<path d="M4.6 8.4h14.8l-1.1 10.2a2 2 0 0 1-2 1.8H7.7a2 2 0 0 1-2-1.8z" fill="currentColor" stroke="none" opacity=".16"/>',
  chart: '<rect x="4.4" y="5.4" width="15.2" height="15.6" rx="3" fill="currentColor" stroke="none" opacity=".12"/>',
  golf: '<path d="M8 4.4l7.8 3.2L8 10.8z" fill="currentColor" stroke="none" opacity=".2"/><rect x="4.4" y="19.8" width="9.4" height="1.6" rx=".8" fill="currentColor" stroke="none" opacity=".16"/>',
};

/* ---------------- 날씨 (WMO 코드) ---------------- */

/**
 * 날씨 아이콘 7종 — 단색 라인이 아니라 색을 가진 면 아이콘(멀티컬러).
 * 해=앰버, 구름=소프트 그레이(아래쪽 음영으로 입체감), 비=블루, 눈=아이스블루, 번개=앰버.
 * 색은 고정 팔레트다(테마 토큰을 쓰지 않는다) — 라이트·다크 양쪽 배경에서 같은 색이
 * 또렷하게 보이도록 명도 폭을 좁게 잡았고, 그라데이션 id 는 인스턴스마다 새로 만든다.
 *
 * 코드 → 종류 매핑은 `weather.ts`(`wxKind`)가 갖고, 이 파일은 모양만 안다.
 */
export type WxKind = "clear" | "partly" | "cloudy" | "fog" | "rain" | "snow" | "thunder";

let wxSeq = 0;

function grad(id: string, stops: Array<[string, string]>, area: [string, string, string, string] = ["0", "0", "0", "1"]): string {
  const [x1, y1, x2, y2] = area;
  return `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" gradientUnits="userSpaceOnUse">${stops
    .map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`)
    .join("")}</linearGradient>`;
}

/** 구름 실루엣 — 겹친 원 + 둥근 사각형(같은 채움이라 이음매가 없다). y 10.2~24.8 */
const CLOUD_BODY =
  '<circle cx="12.6" cy="19.4" r="5.4"/><circle cx="19.6" cy="16.6" r="6.4"/><circle cx="25" cy="20.4" r="4.6"/><rect x="9.2" y="19.4" width="18" height="5.4" rx="2.7"/>';

/** 회색 그라데이션을 세로로 길게 잡아 두 겹 구름이 같은 빛을 받게 한다 */
function cloudGrad(id: string): string {
  return grad(`${id}-cloud`, [["0", "#f8fafc"], ["0.55", "#dbe3ec"], ["1", "#cbd5e1"]], ["16", "9", "16", "27"]);
}

/** 구름 한 덩이 — 아래 1.6px 밝기 차이의 그림자 레이어가 붙어 입체로 읽힌다 */
function cloud(id: string, transform = ""): string {
  const shade = `<g fill="#94a3b8" opacity=".5" transform="translate(0,1.6)">${CLOUD_BODY}</g>`;
  const body = `<g fill="url(#${id}-cloud)">${CLOUD_BODY}</g>`;
  const gloss = `<ellipse cx="19.4" cy="12.9" rx="3.2" ry="1" fill="#ffffff" opacity=".32"/>`;
  return `<g transform="${transform}">${shade}${body}${gloss}</g>`;
}

/** 8방향 햇살 — 반지름 r1~r2 */
function rays(cx: number, cy: number, r1: number, r2: number, width = 2.2, color = "#f59e0b"): string {
  const pts = [0, 45, 90, 135, 180, 225, 270, 315].map((deg) => {
    const a = (deg * Math.PI) / 180;
    const x1 = (cx + Math.cos(a) * r1).toFixed(2);
    const y1 = (cy + Math.sin(a) * r1).toFixed(2);
    const x2 = (cx + Math.cos(a) * r2).toFixed(2);
    const y2 = (cy + Math.sin(a) * r2).toFixed(2);
    return `M${x1} ${y1}L${x2} ${y2}`;
  });
  return `<g stroke="${color}" stroke-width="${width}" stroke-linecap="round" opacity=".92"><path d="${pts.join("")}"/></g>`;
}

/** 눈송이 한 개 — 세 선이 60° 로 교차한다 */
function flake(id: string, cx: number, cy: number, r: number): string {
  const dx = r * 0.866;
  const dy = r * 0.5;
  const n = (v: number): string => v.toFixed(2);
  return `<g stroke="url(#${id}-snow)" stroke-width="1.5" stroke-linecap="round"><path d="M${n(cx)} ${n(cy - r)}V${n(cy + r)}"/><path d="M${n(cx - dx)} ${n(cy - dy)}L${n(cx + dx)} ${n(cy + dy)}"/><path d="M${n(cx - dx)} ${n(cy + dy)}L${n(cx + dx)} ${n(cy - dy)}"/></g>`;
}

/** 날씨 아이콘 하나를 그린다. 색은 SVG 안에 들어 있어 CSS 색과 무관하다. */
function wxSvg(extraClass: string, defs: string, body: string): string {
  const cls = extraClass ? `ic wx-ic ${extraClass}` : "ic wx-ic";
  return `<svg class="${cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true" focusable="false"><defs>${defs}</defs>${body}</svg>`;
}

export function wxIcon(kind: WxKind, extraClass = ""): string {
  const id = `wx${++wxSeq}`;
  const sunGrad = `<radialGradient id="${id}-sun" gradientUnits="userSpaceOnUse" cx="13" cy="12.4" r="10"><stop offset="0" stop-color="#fef3c7"/><stop offset=".58" stop-color="#fbbf24"/><stop offset="1" stop-color="#f59e0b"/></radialGradient>`;
  switch (kind) {
    case "clear":
      return wxSvg(
        extraClass,
        sunGrad,
        `<g stroke="#f59e0b" stroke-width="2.2" stroke-linecap="round" opacity=".9"><path d="M16 2.6v3M16 26.4v3M2.6 16h3M26.4 16h3M6.6 6.6l2.1 2.1M23.3 23.3l2.1 2.1M25.4 6.6l-2.1 2.1M8.7 23.3l-2.1 2.1"/></g>
         <circle cx="16" cy="16" r="7.4" fill="url(#${id}-sun)"/>
         <path d="M16 8.6a7.4 7.4 0 0 0 0 14.8 8.8 8.8 0 0 1 0-14.8z" fill="#f59e0b" opacity=".14"/>`,
      );
    case "partly":
      return wxSvg(
        extraClass,
        sunGrad + cloudGrad(id),
        `${rays(10.8, 10.2, 6.9, 8.9, 2, "#f59e0b")}
         <circle cx="10.8" cy="10.2" r="5.6" fill="url(#${id}-sun)"/>
         ${cloud(id, "translate(1,3.4) scale(1.02)")}`,
      );
    case "cloudy":
      return wxSvg(
        extraClass,
        cloudGrad(id),
        `<g opacity=".92">${cloud(id, "translate(-2.8,-2.6) scale(.84)")}</g>${cloud(id, "translate(2.2,2.6) scale(.92)")}`,
      );
    case "fog":
      return wxSvg(
        extraClass,
        cloudGrad(id),
        `${cloud(id, "translate(0.4,-4.8) scale(.97)")}
         <g stroke="#94a3b8" stroke-width="2.2" stroke-linecap="round">
           <path d="M5.2 22.8h21.6"/><path d="M8.8 26.6h15.4" opacity=".62"/>
         </g>`,
      );
    case "rain":
      return wxSvg(
        extraClass,
        cloudGrad(id) + grad(`${id}-rain`, [["0", "#60a5fa"], ["1", "#3182f6"]], ["16", "19", "16", "28"]),
        `${cloud(id, "translate(1.2,-3.8) scale(.9)")}
         <g stroke="url(#${id}-rain)" stroke-width="2.6" stroke-linecap="round">
           <path d="M11.4 20.4l-1.4 5.6M17.2 20.4l-1.4 5.6M23 20.4l-1.4 5.6"/>
         </g>`,
      );
    case "snow":
      return wxSvg(
        extraClass,
        grad(`${id}-snow`, [["0", "#bae6fd"], ["1", "#38bdf8"]]) + cloudGrad(id),
        `${cloud(id, "translate(1.2,-4) scale(.9)")}
         ${flake(id, 11.4, 22.8, 3.4)}${flake(id, 20.6, 22.8, 3.4)}<circle cx="16" cy="26.4" r="1.5" fill="url(#${id}-snow)"/>`,
      );
    case "thunder":
      return wxSvg(
        extraClass,
        cloudGrad(id) + grad(`${id}-bolt`, [["0", "#fcd34d"], ["1", "#f59e0b"]], ["11", "16", "22", "30"]),
        `${cloud(id, "translate(1.2,-3.8) scale(.9)")}
         <path d="M19.8 15.8h-8.4l5 6.8h-3.8l5.2 8.2-1.6-6 4-.4z" fill="url(#${id}-bolt)" stroke="#f59e0b" stroke-width=".7" stroke-linejoin="round"/>`,
      );
  }
}

/** 선 아이콘. 크기는 CSS(`.ic` 클래스)가 정한다. */
export function icon(name: IconName, extraClass = ""): string {
  const body = PATHS[name];
  const cls = extraClass ? `ic ${extraClass}` : "ic";
  return `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${body}</svg>`;
}

/** 2-톤 아이콘 — 소프트 채움 레이어 + 선. 타일·태그·섹션 헤더에 쓴다. */
export function iconDuo(name: IconName, extraClass = ""): string {
  const back = DUO_BACK[name] ?? "";
  const cls = extraClass ? `ic ${extraClass}` : "ic";
  return `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${back}${PATHS[name]}</svg>`;
}

/** 파스텔 스쿼클 서피스 위의 2-톤 아이콘 (토스 앱 스타일 아이콘 배지) */
export function iconTile(name: IconName, tone: IconTone = "blue", size: "xs" | "sm" | "md" | "lg" = "md"): string {
  return `<span class="ic-tile tone-${tone} size-${size}" aria-hidden="true">${iconDuo(name)}</span>`;
}

/* ---------------- 인포그래피 ---------------- */

/**
 * 값 하나를 눈금 위에 얹는 게이지. 전장·평점처럼 "범위 안에서 어디쯤인가"가
 * 숫자보다 빨리 읽히는 값에 쓴다. 눈금 라벨은 HTML 로 붙여 스크린리더가 읽는다.
 */
export function gauge(opts: {
  value: number;
  min: number;
  max: number;
  ticks?: Array<{ at: number; label: string }>;
  label?: string;
}): string {
  const { value, min, max, ticks = [], label } = opts;
  const span = max - min || 1;
  const pct = Math.max(0, Math.min(100, ((value - min) / span) * 100));
  const tickHTML = ticks
    .map((t) => {
      const x = Math.max(0, Math.min(100, ((t.at - min) / span) * 100));
      return `<span class="gauge-tick" style="left:${x.toFixed(2)}%"><i></i><b>${t.label}</b></span>`;
    })
    .join("");
  // 막대는 SVG 로 그린다 — 눈금·채움·값 위치가 같은 좌표계를 쓴다(가로로 늘어나는 컨테이너에 맞춰 스케일)
  const W = 1000;
  const fillW = Math.max(14, (pct / 100) * W);
  return `<div class="gauge" role="img" aria-label="${label ?? ""}">
    <div class="gauge-bar">
      <svg class="gauge-svg" viewBox="0 0 ${W} 14" preserveAspectRatio="none" aria-hidden="true" focusable="false">
        <rect class="gauge-track" x="0" y="0" width="${W}" height="14" rx="7"/>
        <rect class="gauge-fill" x="0" y="0" width="${fillW.toFixed(1)}" height="14" rx="7"/>
      </svg>
      <span class="gauge-marker" style="left:${pct.toFixed(2)}%"></span>
    </div>
    ${tickHTML ? `<div class="gauge-ticks">${tickHTML}</div>` : ""}
  </div>`;
}

/** 0~5 평점 막대. 숫자는 항상 함께 적어 색만으로 판단하지 않게 한다. */
export function ratingBar(score: number, count?: number | null): string {
  const pct = Math.max(0, Math.min(100, (score / 5) * 100));
  const fill = score >= 4 ? "is-good" : score >= 3.2 ? "is-mid" : "is-low";
  return `<div class="rating">
    <span class="rating-num">${score.toFixed(1)}</span>
    <span class="rating-scale">/5</span>
    <div class="rating-track" role="img" aria-label="${esc(t("rating.aria", { score: score.toFixed(1) }))}">
      <span class="rating-fill ${fill}" style="width:${pct.toFixed(1)}%"></span>
    </div>
    ${count ? `<span class="rating-count">${esc(t("rating.count", { n: count.toLocaleString("ko-KR") }))}</span>` : ""}
  </div>`;
}

/** 영역별 충실도 막대 — 데이터 소개 페이지·관리자 모드가 쓴다. */
export function coverageBar(label: string, value: number, detail = ""): string {
  const pct = Math.max(0, Math.min(100, Math.round(value * 100)));
  return `<div class="cov-row">
    <span class="cov-label">${label}</span>
    <span class="cov-track"><span class="cov-fill" style="width:${pct}%"></span></span>
    <span class="cov-value">${pct}%</span>
    ${detail ? `<span class="cov-detail">${detail}</span>` : ""}
  </div>`;
}
