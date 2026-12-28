import type {
  AlertFile,
  AlertItem,
  AlertPeriod,
  BookingRulesFile,
  BriefingAlert,
  CancelInfo,
  ClusterFile,
  ClusterInfo,
  CourseDetail,
  CourseFacilities,
  CourseFee,
  CourseIndex,
  CourseIndexItem,
  CourseOps,
  CourseSpec,
  CourseStatus,
  CoverageArea,
  DatasetCounts,
  ExtraCourse,
  FacilityKey,
  FeeTableRow,
  FeeMarket,
  NearbyDeliveryProvider,
  OpsKey,
  ParsedCancel,
  ParsedOpen,
  RentalProvider,
  RentalProvidersFile,
  RentalRegion,
  SearchAdapter,
  SearchConfig,
  SidoFile,
  SidoInfo,
  SiteConfig,
} from "../../shared/types";
import { initAdmin, isAdmin } from "./admin.js";
import { createSearchAdapter } from "./search.js";
import { openModal, silentFocus } from "./dialog.js";
import { initTheme } from "./theme.js";
import { coverageBar, gauge, icon, iconDuo, iconTile, ratingBar } from "./icons.js";
import type { IconName, IconTone } from "./icons.js";
import { normalizeCartUnit, teamTotal } from "../../shared/pricing.js";
import type { CartUnit } from "../../shared/pricing.js";
import { costModelFrom, mountCostCard } from "./cost.js";
import type { CostModel, PlayerCount, PlayerInfo } from "./cost.js";
import {
  compareHref,
  comparePageHTML,
  initCompare,
  isCompared,
  syncCompareToggles,
  updateCompareBar,
  wireComparePage,
} from "./compare.js";
import type { CompareColumn } from "./compare.js";
import { createMap } from "./maps.js";
import type { MapController, MapPoint } from "./maps.js";
import { locationSection } from "./location.js";
import type { LocationModel } from "./location.js";
import { renderQa } from "./qa.js";
import { renderReport } from "./report.js";
import { initPWA } from "./pwa.js";
import { initTypographyGuard } from "./typography.js";
import { bookingChannels, channelBlockHTML, wireBookingActions } from "./channels.js";
import type { Channel } from "./channels.js";
import { cleanNote, copyText } from "./text.js";
import { localized } from "./localize.js";
import { mountRoundPlan } from "./roundplan.js";
import type { RoundPlanModel } from "./roundplan.js";
import { renderPrep } from "./prep.js";
import type { PrepFact, PrepModel } from "./prep.js";
import { mountHistory } from "./history.js";
import {
  clearAll as clearSavedAll,
  exportSaved,
  favoriteIds,
  isFavorite,
  pushRecent,
  recentIds,
  syncFavToggles,
  toggleFavorite,
} from "./saved.js";
import { alertsFailed, loadAlerts, renderAlerts, resetAlertsFilter, upcomingClosure } from "./alerts.js";
import { daysBetween, daysSince, dayTypeOf, fmtDay, openInfo, parseISO, today } from "./rules.js";
import {
  applyStaticI18n,
  getLang,
  langOption,
  LANGS,
  membership,
  money,
  onLangChange,
  originalNote,
  setLang,
  t,
} from "./i18n.js";
import type { Lang } from "./i18n.js";
import {
  STATUS,
  badge,
  debounce,
  esc,
  fmtDate,
  fmtNum,
  isCourseStatus,
  isMissing,
  statusOf,
  textOf,
} from "./util.js";

declare global {
  interface Window {
    /** index.html 앞에서 주입할 수 있는 런타임 설정 */
    COURSEBRIEF_CONFIG?: SiteConfig;
  }
}

interface ResolvedConfig {
  dataBase: string;
  pageSize: number;
  repoUrl: string;
  search?: SearchConfig;
}

const DEFAULT_REPO_URL = "https://github.com/glenn-a810/course-brief";

const CONFIG: ResolvedConfig = {
  dataBase: window.COURSEBRIEF_CONFIG?.dataBase ?? "data/v29/",
  pageSize: window.COURSEBRIEF_CONFIG?.pageSize ?? 48,
  repoUrl: window.COURSEBRIEF_CONFIG?.repoUrl ?? DEFAULT_REPO_URL,
  search: window.COURSEBRIEF_CONFIG?.search,
};
const REPO_URL = CONFIG.repoUrl;

/* ---------------- 라벨·아이콘 ---------------- */

/**
 * 라벨 표는 getter 로 둔다 — 언어를 바꾸면 화면을 다시 그리기 전에 이미 새 라벨이 나오고,
 * OPS[k]·FAC[k] 를 쓰는 모든 화면(타일·준비 카드·미확인 목록)이 한 곳에서 함께 바뀐다(L1).
 */
const OPS: Record<OpsKey, string> = {
  get nocaddie() { return t("ops.nocaddie"); },
  get two_player() { return t("ops.two_player"); },
  get three_player() { return t("ops.three_player"); },
  get five_player() { return t("ops.five_player"); },
  get marshal_caddie() { return t("ops.marshal_caddie"); },
  get cart_type() { return t("ops.cart_type"); },
  get cart_entry() { return t("ops.cart_entry"); },
  get bagdrop() { return t("ops.bagdrop"); },
  get mat() { return t("ops.mat"); },
  get checkin() { return t("ops.checkin"); },
  get locker() { return t("ops.locker"); },
  get sauna() { return t("ops.sauna"); },
  get dress() { return t("ops.dress"); },
  get pace() { return t("ops.pace"); },
};
const OPS_ICON: Record<OpsKey, IconName> = {
  nocaddie: "person", two_player: "users", three_player: "users", five_player: "users",
  marshal_caddie: "flag", cart_type: "cart", cart_entry: "cart", bagdrop: "flag",
  mat: "grass", checkin: "clock", locker: "locker", sauna: "steam", dress: "shirt", pace: "clock",
};
const FAC: Record<FacilityKey, string> = {
  get practice() { return t("fac.practice"); },
  get indoor_range() { return t("fac.indoor_range"); },
  get food() { return t("fac.food"); },
  get snack_bar() { return t("fac.snack_bar"); },
  get locker_sauna() { return t("fac.locker_sauna"); },
  get lodging() { return t("fac.lodging"); },
  get other() { return t("fac.other"); },
  get night() { return t("fac.night"); },
  get closed_days() { return t("fac.closed_days"); },
  get shuttle() { return t("fac.shuttle"); },
  get ev_charge() { return t("fac.ev_charge"); },
  get proshop() { return t("fac.proshop"); },
};
const FAC_ICON: Record<FacilityKey, IconName> = {
  practice: "flag", indoor_range: "building", food: "ball", snack_bar: "ball",
  locker_sauna: "steam", lodging: "bed", other: "sparkle", night: "moon",
  closed_days: "calendar", shuttle: "bus", ev_charge: "bolt", proshop: "building",
};
const GRASS: Record<"tee" | "fairway" | "green", string> = {
  get tee() { return t("course.turfTee"); },
  get fairway() { return t("course.turfFairway"); },
  get green() { return t("course.turfGreen"); },
};
const LEVEL: Record<string, "info" | "warn" | "danger"> = { info: "info", caution: "warn", closure: "danger" };

/** 인덱스 태그 코드 → 카드 배지 (build_data_split.py 의 summary_fields 와 짝) */
const TAG_LABEL: Record<string, string> = {
  get n() { return t("tag.n"); },
  get "2"() { return t("tag.2"); },
  get y() { return t("tag.y"); },
  get s() { return t("tag.s"); },
  get l() { return t("tag.l"); },
  get h() { return t("tag.h"); },
  get p() { return t("tag.p"); },
  get f() { return t("tag.f"); },
};
const TAG_ORDER = ["n", "2", "y", "s", "l", "h", "p", "f"];
/** 카드 특징 태그의 2-톤 아이콘과 파스텔 톤 */
const TAG_ICON: Record<string, IconName> = {
  n: "person", "2": "users", y: "moon", s: "steam", l: "bed", h: "bus", p: "flag", f: "food",
};
const TAG_TONE: Record<string, IconTone> = {
  n: "purple", "2": "teal", y: "blue", s: "orange", l: "green", h: "blue", p: "green", f: "yellow",
};

/** 데이터 원문이 값 대신 남긴 '미확인' 표기 — 일반 화면에서는 확인된 값이 아니다 */
const UNKNOWN_TEXT = /미확인|확인\s*안\s*됨|확인하지\s*못한/;
/**
 * 수집·크롤링 상태 메모. 값이 아니라 수집 흔적이므로 일반 화면에서는 값으로 쓰지 않는다.
 * (예: "2026-10~11 공지 미확인(2026-11-26, 홈페이지 접속 차단)")
 */
const COLLECTION_NOTE = /접속\s*차단|접속\s*불가|접속\s*실패|페이지\s*차단|수집\s*실패|수집\s*불가|차단됨|타임\s*아웃|타임아웃|응답\s*없음|로그인\s*필요|HTTP\s*[45]\d\d/;
/** 일반 화면에서 값으로 내보내면 안 되는 표기(미확인 + 수집 상태 메모) */
const INTERNAL_NOTE = new RegExp(`(?:${UNKNOWN_TEXT.source})|(?:${COLLECTION_NOTE.source})`);

const COVERAGE_LABELS: Array<[CoverageArea, () => string, () => string]> = [
  ["basic", () => t("area.basic"), () => t("area.basicDesc")],
  ["course", () => t("area.course"), () => t("area.courseDesc")],
  ["fee", () => t("area.fee"), () => t("area.feeDesc")],
  ["ops", () => t("area.ops"), () => t("area.opsDesc")],
  ["facility", () => t("area.facility"), () => t("area.facilityDesc")],
  ["briefing", () => t("area.briefing"), () => t("area.briefingDesc")],
  ["rental", () => t("area.rental"), () => t("area.rentalDesc")],
];

const SORT_KEYS = [
  "name",
  "fee-asc",
  "fee-desc",
  "holes-desc",
  "total-asc",
  "total-desc",
  "rating-desc",
  "slope-hard",
  "slope-easy",
] as const;
type SortKey = (typeof SORT_KEYS)[number];

/** 정렬 이름표 — 활성 필터 칩·결과 요약이 같은 문구를 쓴다 */
const SORT_LABELS: Record<SortKey, string> = {
  get name() { return t("sort.name"); },
  get "fee-asc"() { return t("sort.feeAsc"); },
  get "fee-desc"() { return t("sort.feeDesc"); },
  get "holes-desc"() { return t("sort.holesDesc"); },
  get "total-asc"() { return t("sort.totalAsc"); },
  get "total-desc"() { return t("sort.totalDesc"); },
  get "rating-desc"() { return t("sort.ratingDesc"); },
  get "slope-hard"() { return t("sort.slopeHard"); },
  get "slope-easy"() { return t("sort.slopeEasy"); },
};

function isSortKey(v: string | null | undefined): v is SortKey {
  return typeof v === "string" && (SORT_KEYS as readonly string[]).includes(v);
}

/* ---------------- 상태 ---------------- */

interface Filters {
  sido: string;
  type: string;
  holes: string;
  fee: string;
  sort: SortKey;
  /** 플레이 조건 태그(n·2·y·s·l·h·p·f) — 모두 만족하는 구장만 남긴다 */
  tags: Set<string>;
  status: Set<CourseStatus>;
}

/** 그린피 요약값과 그 값이 어느 요일 기준인지 함께 들고 다닌다(주말가가 없으면 주중가로 대체) */
type FeeKind = "weekday" | "weekend";

interface CourseGroup {
  key: string;
  name: string;
  cluster: ClusterInfo | null;
  members: CourseIndexItem[];
  holes: number;
  fee: number | null;
  /** 4인 · 18홀 총액(그린피×4 + 카트 + 캐디). 값이 없으면 null */
  total: number | null;
  /** KGA 대표 슬로프 레이팅(L3). 값이 없는 구장은 null → 정렬에서 뒤로 밀고 배지를 그리지 않는다 */
  slope: number | null;
  /** 라운더 평가(5점 만점) — 그룹에서 가장 높은 값 */
  rating: number | null;
  feeKind: FeeKind | null;
  /** 이 요약값이 부킹 채널 관측 최저가인가(공식 요금표 값이 아님) — 카드에 '관측 최저'로 적는다 */
  feeMarket: boolean;
  sido: string;
  sigungu: string;
  statuses: CourseStatus[];
}

interface AppState {
  index: CourseIndex | null;
  clusters: Map<string, ClusterInfo>;
  sido: SidoInfo[];
  rental: RentalProvidersFile | null;
  adapter: SearchAdapter | null;
  q: string;
  filters: Filters;
  shown: number;
  groups: CourseGroup[];
  /** 목록 / 지도 */
  view: "list" | "map";
  /** 목록을 떠날 때의 스크롤 위치 — 상세에서 돌아오면 그 자리로 */
  pendingScroll: number | null;
  /** 마지막 목록 해시(검색·필터 포함) — 상세의 '목록' 링크가 그 조건으로 돌아간다 */
  lastListHash: string;
}

function defaultFilters(): Filters {
  return {
    sido: "",
    type: "",
    holes: "",
    fee: "",
    sort: "name",
    tags: new Set<string>(),
    status: new Set<CourseStatus>(["operating"]),
  };
}

const state: AppState = {
  index: null,
  clusters: new Map<string, ClusterInfo>(),
  sido: [],
  rental: null,
  adapter: null,
  q: "",
  filters: defaultFilters(),
  shown: CONFIG.pageSize,
  groups: [],
  view: "list",
  pendingScroll: null,
  lastListHash: "#/",
};

/** 마크업은 index.html 에 고정돼 있으므로, 없으면 조용히 넘어가지 않고 즉시 알린다. */
function $<T extends Element = HTMLElement>(sel: string): T {
  const node = document.querySelector<T>(sel);
  if (!node) throw new Error(`요소를 찾을 수 없어요: ${sel}`);
  return node;
}

function getIndex(): CourseIndex {
  const index = state.index;
  if (!index) throw new Error("데이터가 아직 로드되지 않았어요");
  return index;
}

function getAdapter(): SearchAdapter {
  const adapter = state.adapter;
  if (!adapter) throw new Error("검색 어댑터가 아직 준비되지 않았어요");
  return adapter;
}

function won(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "";
  return money(n);
}

/* ---------------- 데이터 ---------------- */

/**
 * JSON 경계. 원격 데이터는 스키마(`data/v29/schema.md`)를 따르며,
 * 여기서는 T 로 좁혀서 넘긴다(필드 단위 검증은 data:check 담당).
 */
async function loadJSON<T>(name: string, version?: string): Promise<T> {
  // 구장 상세 JSON 은 CDN·브라우저에 하루 캐시된다. 데이터가 갱신되면 URL 의 v 가 바뀌어
  // 이전 방문자가 옛 상세를 보지 않게 한다(값 자체는 정적 파일이라 no-cache 로 매번 확인).
  const q = version ? `${name.includes("?") ? "&" : "?"}v=${encodeURIComponent(version)}` : "";
  const res = await fetch(`${CONFIG.dataBase}${name}${q}`, { cache: "no-cache" });
  if (!res.ok) throw new Error(`${name} ${res.status}`);
  return (await res.json()) as T;
}

async function boot(): Promise<void> {
  const skeletons = $<HTMLElement>("#results").innerHTML;
  try {
    const [index, clusters, sido, rental] = await Promise.all([
      loadJSON<CourseIndex>("index.json"),
      loadJSON<ClusterFile>("clusters.json").catch((): ClusterFile => ({ clusters: [] })),
      loadJSON<SidoFile>("sido.json").catch((): SidoFile => ({ sido: [] })),
      loadJSON<RentalProvidersFile>("rental_providers.json").catch((): null => null),
    ]);
    state.index = index;
    state.rental = rental;
    for (const c of index.clusters ?? clusters.clusters ?? []) state.clusters.set(c.id, c);
    state.sido = sido.sido ?? index.sido ?? [];
    state.adapter = await createSearchAdapter(CONFIG, { courses: index.courses });
    // 휴장·정비 일정은 목록 배지·캘린더 화면이 함께 쓴다. 실패해도 목록은 정상 동작한다.
    await loadAlerts(CONFIG.dataBase);
    buildStaticUI();
    // 숫자·날짜·전화번호가 줄바꿈에서 끊기지 않게 하는 타이포 가드(렌더가 바뀌어도 계속 지킨다)
    initTypographyGuard();
    // M8 — 오프라인 셸 등록. 즐겨찾기 구장 JSON 은 미리 캐시해 둔다
    initPWA(CONFIG.dataBase, favoriteIds());
    initCompare(() => {
      syncCompareToggles(document);
      updateCompareBar();
    });
    await route();
    window.addEventListener("hashchange", () => {
      state.shown = CONFIG.pageSize;
      void route();
    });
  } catch (err) {
    console.error(err);
    showBootError(err, skeletons);
  }
}

/** 데이터 로딩 실패 — 개발자용 안내가 아니라 사용자가 할 수 있는 일과 재시도 버튼을 준다 */
function showBootError(err: unknown, skeleton: string): void {
  const message = err instanceof Error ? err.message : String(err);
  $<HTMLElement>("#results").setAttribute("aria-busy", "false");
  $<HTMLElement>("#results").innerHTML = `<div class="state-box" role="alert">
    <span class="state-icon">${icon("alert")}</span>
    <h2 class="state-title">${esc(t("boot.failTitle"))}</h2>
    <p class="state-desc">${esc(t("boot.failDesc"))}</p>
    <p class="state-meta">${esc(message)}</p>
    <button class="btn" type="button" id="boot-retry">${esc(t("detail.retry"))}</button>
  </div>`;
  $<HTMLButtonElement>("#boot-retry").addEventListener("click", () => {
    $<HTMLElement>("#results").innerHTML = skeleton;
    $<HTMLElement>("#results").setAttribute("aria-busy", "true");
    void boot();
  });
}

function paintFooterMeta(): void {
  const d = getIndex().dataset;
  const counts = t("foot.counts", { n: d.counts.total, detail: d.counts.with_detail, summary: d.counts.master_only });
  $<HTMLElement>("#footer-meta").textContent = isAdmin()
    ? `${d.version} · ${fmtDate(d.built_at)} 기준 · ${counts}`
    : `${t("foot.updated", { date: fmtDate(d.built_at) })} · ${counts}`;
}

function updatedAt(...values: Array<string | null | undefined>): string {
  const value = values.find((v): v is string => typeof v === "string" && v.length >= 10);
  return value ? fmtDate(value) : "";
}

function courseUpdatedAt(detail: CourseDetail | null): string {
  return updatedAt(detail?.meta?.normalized_at, detail?.meta?.generated_at, getIndex().dataset.built_at);
}

function statusCount(counts: DatasetCounts, status: CourseStatus): number {
  return counts[status] ?? 0;
}

function buildStaticUI(): void {
  const d = getIndex().dataset;
  paintHeroTitle(d.counts.total);
  paintFooterMeta();
  paintFilterOptions();

  // 상태 칩은 데이터의 건수로 만든다 — 라벨과 숫자를 분리해 스크린리더가 "영업중 512곳"으로 읽게 한다
  const chips = $<HTMLElement>("#status-chips");
  chips.innerHTML = (Object.keys(STATUS) as CourseStatus[]).map((st) => {
    const meta = STATUS[st];
    const n = statusCount(d.counts, st);
    return `<button class="chip" type="button" data-status="${st}" aria-pressed="${state.filters.status.has(st)}"
      aria-label="${esc(meta.label)} ${n}"><span>${esc(meta.label)}</span><span class="chip-n">${n}</span></button>`;
  }).join("");

  paintTagRow();
  paintTagChips();
}

/** 목록 첫 화면 제목 — 언어를 바꾸면 숫자와 함께 다시 쓴다 */
function paintHeroTitle(total: number): void {
  $<HTMLElement>("#hero-title").textContent = t("list.heroTitle", { n: total.toLocaleString(getLang() === "ko" ? "ko-KR" : "en-US") });
}

/**
 * 필터·정렬 select 의 값은 URL 해시와 같아야 하므로 option value 는 고정하고 라벨만 바꿔 단다.
 * 언어를 바꿀 때마다 다시 만든다(`rerenderForLang`).
 */
function paintFilterOptions(): void {
  const sel = $<HTMLSelectElement>("#f-sido");
  const keepSido = sel.value;
  sel.innerHTML = `<option value="">${esc(t("common.all"))}</option>`;
  for (const s of state.sido) {
    const o = document.createElement("option");
    o.value = s.code;
    o.textContent = `${sidoLabel(s)} (${s.count})`;
    sel.appendChild(o);
  }
  sel.value = keepSido;

  const typeSel = $<HTMLSelectElement>("#f-type");
  const keepType = typeSel.value;
  typeSel.innerHTML = `<option value="">${esc(t("common.all"))}</option>` +
    [["대중제", "type.public"], ["회원제", "type.member"], ["비회원제", "type.nonmember"]]
      .map(([v, k]) => `<option value="${v}">${esc(t(k))}</option>`).join("");
  typeSel.value = keepType;

  const holesSel = $<HTMLSelectElement>("#f-holes");
  const keepHoles = holesSel.value;
  holesSel.innerHTML = `<option value="">${esc(t("common.all"))}</option>` +
    ["9", "18", "27"].map((v) => `<option value="${v}">${esc(t(`opt.holes${v}`))}</option>`).join("") +
    `<option value="36">${esc(t("filter.holesOver"))}</option>`;
  holesSel.value = keepHoles;

  const feeSel = $<HTMLSelectElement>("#f-fee");
  const keepFee = feeSel.value;
  feeSel.innerHTML = `<option value="">${esc(t("common.all"))}</option>` +
    [10, 15, 20, 30].map((m) => `<option value="${m * 10000}">${esc(t("filter.feeUnder", { amount: (m * 10000).toLocaleString("en-US") }))}</option>`).join("");
  feeSel.value = keepFee;

  const sortSel = $<HTMLSelectElement>("#f-sort");
  const keepSort = sortSel.value;
  sortSel.innerHTML = SORT_KEYS.map((k) => `<option value="${k}">${esc(SORT_LABELS[k])}</option>`).join("");
  sortSel.value = keepSort;
}

/** 플레이 조건 칩(8종) — 카드 배지로만 있던 조건을 필터로 끌어올린다 */
function paintTagRow(): void {
  $<HTMLElement>("#tag-chips").innerHTML = TAG_ORDER.map((t0) => `<button class="chip" type="button" data-tag="${t0}"
      aria-pressed="false" aria-label="${esc(TAG_LABEL[t0])}"><span class="chip-ic" aria-hidden="true">${
      iconDuo(TAG_ICON[t0] ?? "sparkle", "chip-ic-svg")}</span><span>${esc(TAG_LABEL[t0])}</span><span class="chip-n">—</span></button>`).join("");
}

/**
 * 조건 칩의 숫자는 지금 걸린 다른 필터(상태·지역·형태·홀수·요금)까지 반영한다.
 * 조건 태그는 데이터에 '확인된 값'만 담기므로, 숫자가 없으면 0이 아니라 — 로 둔다.
 */
function paintTagChips(): void {
  const row = $<HTMLElement>("#tag-chips");
  const courses = state.index?.courses ?? [];
  const base = courses.filter((c) => passesFilters(c, false, true));
  const counts = new Map<string, number>();
  for (const c of base) {
    for (const code of c.tags ?? "") if (TAG_LABEL[code]) counts.set(code, (counts.get(code) ?? 0) + 1);
  }
  for (const btn of row.querySelectorAll<HTMLButtonElement>(".chip[data-tag]")) {
    const code = btn.dataset.tag ?? "";
    const on = state.filters.tags.has(code);
    btn.classList.toggle("is-on", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    const n = counts.get(code) ?? 0;
    btn.setAttribute("aria-label", `${TAG_LABEL[code] ?? code} ${n}`);
    const num = btn.querySelector<HTMLElement>(".chip-n");
    if (num) num.textContent = String(n);
  }
}

/* ---------------- 상태·URL ---------------- */

function sidoLabel(s: SidoInfo): string {
  if (s.code === "12") return "전남·광주";
  return s.short || s.name;
}

function readHashQuery(): URLSearchParams {
  const hash = location.hash.replace(/^#/, "").split("#")[0];
  const qi = hash.indexOf("?");
  if (qi < 0) return new URLSearchParams();
  return new URLSearchParams(hash.slice(qi + 1));
}

function hashQueryFromState(): string {
  const f = state.filters;
  const p = new URLSearchParams();
  if (state.q) p.set("q", state.q);
  if (f.sido) p.set("sido", f.sido);
  if (f.type) p.set("type", f.type);
  if (f.holes) p.set("holes", f.holes);
  if (f.fee) p.set("fee", f.fee);
  if (f.tags.size) p.set("tags", [...f.tags].join(","));
  if (f.sort !== "name") p.set("sort", f.sort);
  if (state.view === "map") p.set("view", "map");
  const st = [...f.status];
  if (st.length !== 1 || st[0] !== "operating") p.set("status", st.join(","));
  const qs = p.toString();
  return qs ? `#/?${qs}` : "#/";
}

function syncHash(): void {
  history.replaceState(null, "", hashQueryFromState());
}

function applyHashQuery(params: URLSearchParams): void {
  state.q = params.get("q") ?? "";
  const qInput = $<HTMLInputElement>("#q");
  if (qInput.value !== state.q) qInput.value = state.q;
  $<HTMLButtonElement>("#q-clear").hidden = !state.q;
  const f = state.filters;
  f.sido = params.get("sido") ?? "";
  f.type = params.get("type") ?? "";
  f.holes = params.get("holes") ?? "";
  f.fee = params.get("fee") ?? "";
  const sort = params.get("sort") ?? "name";
  f.sort = isSortKey(sort) ? sort : "name";
  const tagParam = params.get("tags") ?? "";
  f.tags = new Set<string>(tagParam.split(",").filter((t) => Boolean(TAG_LABEL[t])));
  state.view = params.get("view") === "map" ? "map" : "list";
  const st = params.get("status");
  f.status = new Set<CourseStatus>(st ? st.split(",").filter((s) => isCourseStatus(s)) : ["operating"]);
  $<HTMLSelectElement>("#f-sido").value = f.sido;
  $<HTMLSelectElement>("#f-type").value = f.type;
  $<HTMLSelectElement>("#f-holes").value = f.holes;
  $<HTMLSelectElement>("#f-fee").value = f.fee;
  $<HTMLSelectElement>("#f-sort").value = f.sort;
  paintChips();
  paintTagChips();
}

function paintChips(): void {
  for (const btn of $<HTMLElement>("#status-chips").querySelectorAll<HTMLButtonElement>(".chip")) {
    const status = btn.dataset.status;
    const on = isCourseStatus(status) && state.filters.status.has(status);
    btn.classList.toggle("is-on", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
  }
}

/* ---------------- 목록 ---------------- */

function buildGroups(courses: CourseIndexItem[]): CourseGroup[] {
  const grouped = new Map<string, CourseIndexItem[]>();
  for (const c of courses) {
    const key = c.cluster && state.clusters.has(c.cluster) ? c.cluster : `id:${c.id}`;
    const bucket = grouped.get(key);
    if (bucket) bucket.push(c);
    else grouped.set(key, [c]);
  }
  const groups: CourseGroup[] = [];
  for (const [key, members] of grouped) {
    const cluster = key.startsWith("id:") ? null : state.clusters.get(key) ?? null;
    const holes = members.reduce((a, m) => a + (m.holes ?? 0), 0);
    const cheapest = cheapestFee(members);
    const totals = members.map(totalFour).filter((v): v is number => v != null);
    const ratings = members.map((m) => m.rating).filter((v): v is number => typeof v === "number");
    groups.push({
      key,
      name: cluster?.name || members[0].name,
      cluster,
      members: [...members].sort((a, b) => (b.holes ?? 0) - (a.holes ?? 0)),
      holes,
      fee: cheapest?.value ?? null,
      total: totals.length ? Math.min(...totals) : null,
      slope: (() => {
        const vals = members.map((m) => m.slope?.value).filter((v): v is number => typeof v === "number");
        return vals.length ? Math.max(...vals) : null;
      })(),
      rating: ratings.length ? Math.max(...ratings) : null,
      feeKind: cheapest?.kind ?? null,
      feeMarket: cheapest?.market === true,
      sido: members[0].sido,
      sigungu: [...new Set(members.map((m) => m.sigungu).filter(Boolean))].join(", "),
      statuses: [...new Set(members.map((m) => m.status))],
    });
  }
  return groups;
}

/** 그룹 안에서 가장 싼 그린피와 그 요일 구분. 주말가가 없으면 주중가를 쓴다 */
function cheapestFee(members: CourseIndexItem[]): { value: number; kind: FeeKind; market: boolean } | null {
  let best: { value: number; kind: FeeKind; market: boolean } | null = null;
  for (const m of members) {
    const weekend = m.green_fee?.weekend;
    const weekday = m.green_fee?.weekday;
    // 인덱스 basis 가 market 이면 이 값은 공식 정가가 아니라 부킹 채널 관측 최저가다
    const market = isMarketBasis(m.green_fee?.basis);
    const pick: { value: number; kind: FeeKind; market: boolean } | null = weekend != null
      ? { value: weekend, kind: "weekend", market }
      : weekday != null ? { value: weekday, kind: "weekday", market } : null;
    if (pick && (best === null || pick.value < best.value)) best = pick;
  }
  return best;
}

/** 4인 총액 — 그린피 4인분 + 카트(확인된 청구 단위) + 캐디(팀 1회). 그린피가 없으면 null */
function totalFour(m: CourseIndexItem): number | null {
  const green = m.green_fee?.weekend ?? m.green_fee?.weekday;
  if (green == null) return null;
  return teamTotal({
    greenPerPerson: green,
    players: 4,
    cart: m.cart ?? null,
    cartUnit: normalizeCartUnit(m.cart_unit),
    caddie: m.caddie ?? null,
  }).total;
}

function passesFilters(c: CourseIndexItem, skipStatus = false, skipTags = false): boolean {
  const f = state.filters;
  if (!skipStatus && f.status.size && !f.status.has(c.status)) return false;
  if (f.sido && c.sido_code !== f.sido) return false;
  if (f.type && c.type !== f.type) return false;
  if (!skipTags && f.tags.size) {
    const have = c.tags ?? "";
    for (const t of f.tags) if (!have.includes(t)) return false;
  }
  if (f.holes) {
    const h = c.holes ?? 0;
    if (f.holes === "36" ? h < 36 : h !== Number(f.holes)) return false;
  }
  if (f.fee) {
    const v = c.green_fee?.weekend ?? c.green_fee?.weekday;
    if (v == null || v > Number(f.fee)) return false;
  }
  return true;
}

function sortGroups(groups: CourseGroup[]): CourseGroup[] {
  const s = state.filters.sort;
  const arr = [...groups];
  const byName = (a: CourseGroup, b: CourseGroup): number => a.name.localeCompare(b.name, "ko");
  if (s === "fee-asc") arr.sort((a, b) => (a.fee ?? Infinity) - (b.fee ?? Infinity) || byName(a, b));
  else if (s === "fee-desc") arr.sort((a, b) => (b.fee ?? -1) - (a.fee ?? -1) || byName(a, b));
  else if (s === "holes-desc") arr.sort((a, b) => b.holes - a.holes || byName(a, b));
  else if (s === "total-asc") arr.sort((a, b) => (a.total ?? Infinity) - (b.total ?? Infinity) || byName(a, b));
  else if (s === "total-desc") arr.sort((a, b) => (b.total ?? -1) - (a.total ?? -1) || byName(a, b));
  else if (s === "rating-desc") arr.sort((a, b) => (b.rating ?? -1) - (a.rating ?? -1) || byName(a, b));
  // 슬로프 정렬 — 값이 없는 구장(null)은 어느 방향에서도 뒤로 보낸다(미확인을 0으로 취급하지 않는다)
  else if (s === "slope-hard") arr.sort((a, b) => (b.slope ?? -1) - (a.slope ?? -1) || byName(a, b));
  else if (s === "slope-easy") arr.sort((a, b) => (a.slope ?? Infinity) - (b.slope ?? Infinity) || byName(a, b));
  else arr.sort(byName);
  return arr;
}

/** 검색어와 일치한 부분을 강조한다(이스케이프 후 안전하게 삽입) */
function highlight(text: string, q: string): string {
  if (!q) return esc(text);
  const idx = text.toLowerCase().indexOf(q.toLowerCase());
  if (idx < 0) return esc(text);
  return `${esc(text.slice(0, idx))}<mark>${esc(text.slice(idx, idx + q.length))}</mark>${esc(text.slice(idx + q.length))}`;
}

async function renderList({ reset = false }: { reset?: boolean } = {}): Promise<void> {
  const index = getIndex();
  const courses = index.courses;
  const resultsEl = $<HTMLElement>("#results");
  resultsEl.setAttribute("aria-busy", "true");

  let allowed: Map<string, number> | null = null;
  if (state.q) {
    const res = await getAdapter().search({ text: state.q, limit: 0 });
    allowed = new Map((res ?? []).map((r) => [r.id, r.score]));
  }

  const matched = allowed;
  const filtered = courses.filter((c) => (matched ? matched.has(c.id) : true) && passesFilters(c));
  const groups = sortGroups(buildGroups(filtered));
  if (matched) {
    // 검색 점수 순서를 유지(그룹은 최고 점수 기준)
    groups.sort((a, b) => {
      const sa = Math.max(...a.members.map((m) => matched.get(m.id) ?? 0));
      const sb = Math.max(...b.members.map((m) => matched.get(m.id) ?? 0));
      return sb - sa;
    });
  }
  state.groups = groups;

  const total = courses.length;
  const n = groups.length;
  const courseCount = filtered.length;
  // 상태 필터로만 빠진 수 — "숨김"은 이 값이다
  const withoutStatus = courses.filter((c) => (matched ? matched.has(c.id) : true) && passesFilters(c, true));
  const hidden = withoutStatus.length - courseCount;
  const searchHits = matched ? matched.size : total;

  const num = (v: number): string => v.toLocaleString(getLang() === "ko" ? "ko-KR" : "en-US");
  const stLabel = state.filters.status.size
    ? [...state.filters.status].map((s) => statusOf(s).label).join(" · ")
    : t("common.all");

  $<HTMLElement>("#result-count").innerHTML =
    `<strong>${t("list.shown", { n: num(n) })}</strong>` +
    `<span class="sep">·</span>${t("list.courseCount", { n: num(courseCount) })}` +
    `<span class="sep">·</span>${t("list.totalCount", { n: num(total) })}` +
    (hidden > 0 ? `<button type="button" class="link-btn" id="show-hidden">${t("list.showHidden", { n: num(hidden) })}</button>` : "");

  // 검색 + 필터가 겹쳐 결과가 줄었을 때, 무엇 때문에 줄었는지 알려 준다
  const note = $<HTMLElement>("#filter-note");
  const excludedByFilter = matched ? searchHits - courseCount : 0;
  if (matched && excludedByFilter > 0) {
    note.hidden = false;
    note.innerHTML = t("list.excludeNote", { total: num(searchHits), excluded: num(searchHits - courseCount) }) +
      `<button type="button" class="link-btn" id="keep-search-reset">${t("list.keepSearchOnly")}</button>`;
  } else {
    note.hidden = true;
    note.textContent = "";
  }

  renderActiveFilters();
  const status = $<HTMLElement>("#result-status");
  status.textContent = t("list.statusLine", { label: stLabel, n: num(n) }) +
    (hidden > 0 ? `. ${t("list.hiddenNote", { n: num(hidden) })}` : "") +
    (state.q ? ` ${t("list.searchTerm", { q: state.q })}` : "");

  if (reset) state.shown = CONFIG.pageSize;
  const slice = groups.slice(0, state.shown);
  resultsEl.innerHTML = slice.map((g) => cardHTML(g)).join("");
  resultsEl.setAttribute("aria-busy", "false");
  $<HTMLElement>("#empty").hidden = n > 0;
  if (n === 0) $<HTMLElement>("#empty-desc").textContent = emptyDescription();
  $<HTMLElement>("#empty-status").hidden = hidden <= 0;
  const more = $<HTMLButtonElement>("#more");
  more.hidden = n <= state.shown;
  more.innerHTML = `${t("common.more")} <span class="more-count">${state.shown} / ${n}</span>`;

  paintTagChips();
  syncCompareToggles(resultsEl);
  syncFavToggles(resultsEl);
  updateCompareBar();
  applyViewMode();
}

/* ---------------- 보기 전환 · 지도 ---------------- */

let mapController: MapController | null = null;

function ensureMap(): MapController | null {
  if (mapController) return mapController;
  const canvas = document.querySelector<HTMLElement>("#map-canvas");
  const shell = document.querySelector<HTMLElement>("#map-shell");
  const fallback = document.querySelector<HTMLElement>("#map-fallback");
  if (!canvas || !shell || !fallback) return null;
  mapController = createMap({ canvas, shell, fallback, onFallback: () => undefined });
  return mapController;
}

/** 필터 결과(그룹) → 지도 핀. 좌표가 없는 구장은 지도에서 빠진다 */
function mapPointsFromGroups(groups: CourseGroup[]): MapPoint[] {
  const points: MapPoint[] = [];
  for (const g of groups) {
    const head = g.members.find((m) => m.lat != null && m.lng != null);
    if (!head || head.lat == null || head.lng == null) continue;
    points.push({
      id: head.id,
      name: g.name,
      lat: head.lat,
      lng: head.lng,
      fee: g.fee,
      region: [g.sido, g.sigungu].filter(Boolean).join(" "),
      members: g.members.length > 1 ? g.members.map((m) => ({ id: m.id, name: m.name })) : [],
    });
  }
  return points;
}

/** 목록/지도 상태를 화면과 URL 에 맞춘다 */
function applyViewMode(): void {
  const onMap = state.view === "map";
  $<HTMLElement>("#map-panel").hidden = !onMap;
  $<HTMLElement>("#results").hidden = onMap;
  $<HTMLElement>("#empty").hidden = onMap || state.groups.length > 0;
  const more = $<HTMLButtonElement>("#more");
  more.hidden = onMap || state.groups.length <= state.shown;
  for (const btn of document.querySelectorAll<HTMLButtonElement>(".view-btn")) {
    const on = btn.dataset.view === state.view;
    btn.classList.toggle("is-on", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
  }
  if (onMap) {
    const ctrl = ensureMap();
    ctrl?.update(mapPointsFromGroups(state.groups));
    ctrl?.invalidate();
  }
}

function setViewMode(mode: "list" | "map"): void {
  if (state.view === mode) {
    if (mode === "map") mapController?.invalidate();
    return;
  }
  state.view = mode;
  syncHash();
  applyViewMode();
}

function emptyDescription(): string {
  const parts: string[] = [];
  if (state.q) parts.push(`‘${state.q}’`);
  if (state.filters.sido) parts.push(t("filter.region"));
  if (state.filters.type) parts.push(t("filter.type"));
  if (state.filters.holes) parts.push(t("filter.holes"));
  if (state.filters.fee) parts.push(t("filter.fee"));
  if (state.filters.tags.size) parts.push(`${t("filter.tags")} ${[...state.filters.tags].map((x) => TAG_LABEL[x] ?? x).join("·")}`);
  if (!parts.length) return t("list.emptyDefault");
  if (parts.length === 1 && state.q) {
    return t("list.emptySearch", { q: state.q });
  }
  return t("list.emptyWiden", { parts: parts.join(" · ") });
}

function renderActiveFilters(): void {
  const f = state.filters;
  const parts: string[] = [];
  const add = (label: string, key: string): void => {
    parts.push(`<button type="button" class="filter-chip" data-clear="${key}" aria-label="${esc(t("filter.clearAria", { label }))}">
      ${esc(label)}<span class="filter-chip-x" aria-hidden="true">✕</span></button>`);
  };
  if (state.q) add(`‘${state.q}’`, "q");
  if (f.sido) {
    const s = state.sido.find((x) => x.code === f.sido);
    add(s ? sidoLabel(s) : f.sido, "sido");
  }
  if (f.type) add(membership(f.type), "type");
  if (f.holes) add(f.holes === "36" ? t("filter.holesOver") : t("filter.holesValue", { n: f.holes }), "holes");
  if (f.fee) add(t("filter.feeUnder", { amount: Number(f.fee).toLocaleString("en-US") }), "fee");
  for (const code of f.tags) add(TAG_LABEL[code] ?? code, `tag:${code}`);
  if (f.sort !== "name") add(SORT_LABELS[f.sort], "sort");
  if (f.status.size !== 1 || !f.status.has("operating")) add(t("filter.statusCount", { n: f.status.size }), "status");
  const box = $<HTMLElement>("#active-filters");
  box.innerHTML = parts.join("");
  const count = $<HTMLElement>("#filter-count");
  const activeCount = parts.length;
  count.hidden = activeCount === 0;
  count.textContent = String(activeCount);
}

function cardHTML(g: CourseGroup, opts: { openLine?: string } = {}): string {
  // 카드 이름·지역도 구장 JSON 의 번역이 있으면 화면 언어로(없으면 원본 그대로)
  const single = g.members.length === 1 ? localized(g.members[0], getLang()) : null;
  const s = g.statuses.length === 1 ? g.statuses[0] : "operating";
  const st = statusOf(s);
  const fee = g.fee;
  const feeLabel = g.feeMarket ? t("common.market") : g.feeKind === "weekday" ? t("common.weekday") : t("common.weekend");
  const stale = g.statuses.every((x) => x === "closed" || x === "suspended");
  const tags = (single?.tags ?? "").split("").filter((t) => TAG_LABEL[t]).slice(0, 3);
  const rating = single?.rating;

  // 값이 없으면 가격 영역을 비운다 — 자리표시자 대신 하단 '상세 보기'만 남긴다
  const feeAge = daysSince(single?.green_fee?.as_of);
  const feeStale = feeAge != null && feeAge > 90;
  const feeBlock = fee == null
    ? ""
    : `<span class="card-fee${stale ? " is-stale" : ""}">
        <span class="fee-label">${stale ? t("card.lastChecked") : feeLabel}${feeStale ? ` <span class="stale-dot" title="${esc(t("card.staleFee"))}">${esc(t("common.stale90"))}</span>` : ""}</span>
        <span class="fee-value">${won(fee)}</span><span class="fee-tilde">~</span>
      </span>`;

  const sub = single
    ? [single.sido, single.sigungu].filter(Boolean).join(" ")
    : g.members.map((m) => `${m.name}${m.holes ? ` ${t("filter.holesValue", { n: m.holes })}` : ""}`).join(" · ");

  // 확인된 값만 남긴다 — 값이 없는 줄은 자리표시자 없이 생략한다
  const type = single?.type && !UNKNOWN_TEXT.test(single.type) ? membership(single.type) : "";
  const stats = [
    g.holes ? `<span class="stat-pill"><b>${g.holes}</b>${t("card.holesUnit")}</span>` : "",
    type ? `<span class="stat-pill">${esc(type)}</span>` : "",
    // L3 — KGA 대표 슬로프. 없는 구장은 배지 자체를 그리지 않는다
    single?.slope?.value != null
      ? `<span class="stat-pill stat-slope" title="${esc(t("detail.slopeBadgeTitle"))}">${icon("gauge")}${esc(t("detail.slopeBadge", { n: single.slope.value }))}</span>`
      : "",
    rating !== undefined ? `<span class="stat-pill stat-rating" title="${esc(t("detail.kpiRating"))}"><span class="pill-star" aria-hidden="true">${icon("star")}</span>${rating.toFixed(1)}<span class="pill-scale">/5</span></span>` : "",
  ].filter(Boolean).join("");

  const statsHTML = stats ? `<div class="card-stats">${stats}</div>` : "";
  const tagHTML = tags.length
    ? `<div class="card-tags">${tags.map((t) => `<span class="tag tone-${TAG_TONE[t] ?? "blue"}">${
      iconDuo(TAG_ICON[t] ?? "sparkle")}${esc(TAG_LABEL[t])}</span>`).join("")}</div>`
    : "";

  // 공지 날짜가 비어 있으면 꼬리표에 날짜 칸을 만들지 않는다. 90일이 지난 공지는 '오래됨'으로 구분한다(M9)
  const noticeDate = fmtDate(single?.notice);
  const noticeAge = daysSince(single?.notice);
  const noticeStale = noticeAge != null && noticeAge > 90;
  const noticeBadge = single?.notice?.trim()
    ? `<span class="notice-dot${noticeStale ? " is-stale" : ""}" title="${esc(t("card.noticeTitle", { date: noticeDate }))}${noticeStale ? ` · ${esc(t("card.noticeStale"))}` : ""}">${icon("bell")}${esc(t("card.notice"))}</span>`
    : "";
  // 휴장·정비 일정이 잡혀 있으면 카드에서 바로 보인다(M3)
  const closure = single ? upcomingClosure(single.id) : null;
  const alertBadge = closure
    ? `<span class="alert-tag" title="${esc(t("card.closureTitle", { title: closure.title }))}">${icon("alert")}${esc(t("card.closure"))}</span>`
    : "";
  // 카드에서는 자리를 아끼려 아이콘만 — 상태는 색·aria-pressed 로 읽는다
  const fav = single
    ? `<button type="button" class="fav-toggle is-icon${isFavorite(single.id) ? " is-on" : ""}" data-fav="${esc(single.id)}"
        data-fav-name="${esc(single.name)}" aria-pressed="${isFavorite(single.id)}" aria-label="${esc(single.name)} ${isFavorite(single.id) ? t("card.favRemove") : t("card.favAdd")}" title="${isFavorite(single.id) ? t("card.favRemove") : t("card.favAdd")}">
        <span class="fav-toggle-ic" aria-hidden="true">${icon("star")}</span>
      </button>`
    : "";

  const body = (footRight: string): string => `<div class="card-head">
      <div class="card-id">
        <h3 class="card-name">${highlight(single ? single.name : g.name, state.q)}</h3>
        <p class="card-sub">${esc(sub)}</p>
      </div>
      <span class="badge ${st.tone}">${esc(st.label)}</span>
    </div>
    ${statsHTML}
    ${tagHTML}
    ${alertBadge || noticeBadge ? `<div class="card-flags">${alertBadge}${noticeBadge}</div>` : ""}
    ${opts.openLine ? `<p class="card-open">${icon("calendar")}<span>${opts.openLine}</span></p>` : ""}
    <div class="card-foot">${feeBlock}<span class="card-foot-right">${footRight}</span></div>`;

  if (single) {
    // 카드 전체가 상세 링크다. 비교 버튼은 링크 위에 올려 따로 눌리게 한다(중첩 링크·버튼 회피)
    const on = isCompared(single.id);
    const label = on ? t("card.compareRemove") : t("card.compareAdd");
    const cmp = `<button type="button" class="cmp-toggle${on ? " is-on" : ""}" data-cmp="${esc(single.id)}"
        data-cmp-name="${esc(single.name)}" aria-pressed="${on}" aria-label="${esc(single.name)} ${label}" title="${label}">
        <span class="cmp-toggle-ic" aria-hidden="true">${icon("check")}</span><span class="cmp-toggle-text">${on ? t("card.compared") : t("card.compare")}</span>
      </button>`;
    return `<div class="card is-link">
      <a class="card-hit" href="#/c/${esc(single.id)}" data-card="${esc(single.id)}" aria-label="${esc(t("card.viewDetailAria", { name: single.name }))}"></a>
      ${body(`${fav}${cmp}`)}
    </div>`;
  }
  return `<div class="card card-group">
      <div class="card-head">
        <div class="card-id">
          <h3 class="card-name">${highlight(g.name, state.q)}</h3>
          <p class="card-sub">${esc(t("card.sameSite", { n: g.members.length }))}</p>
        </div>
        <span class="badge ${st.tone}">${esc(st.label)}</span>
      </div>
      ${g.holes ? `<div class="card-stats"><span class="stat-pill"><b>${g.holes}</b>${t("card.holesSum")}</span></div>` : ""}
      <div class="card-members">${g.members.map((m) => {
        const ms = statusOf(m.status);
        return `<a class="member-link" href="#/c/${esc(m.id)}">${esc(m.name)}${m.holes ? ` · ${esc(t("filter.holesValue", { n: m.holes }))}` : ""}${
          m.status !== "operating" ? ` <span class="badge ${ms.tone}">${esc(ms.label)}</span>` : ""}</a>`;
      }).join("")}</div>
      <div class="card-foot">${feeBlock}<span class="card-foot-right"><span class="card-cta">${esc(t("card.chooseCourse"))}${icon("chevron")}</span></span></div>
    </div>`;
}

/* ---------------- 상세 ---------------- */

/** 현재 상세 DOM 에 그려진 구장 id. 같은 구장의 영역 앵커 이동은 다시 그리지 않는다 */
let renderedDetailId: string | null = null;
let sectionObserver: IntersectionObserver | null = null;

interface FeeSlot {
  value: number | null;
  source: "official" | "market" | null;
}

interface FeeView {
  /** 공식 요금표(정가) — 관측 최저가로 대체하지 않는다 */
  weekday: FeeSlot;
  weekend: FeeSlot;
  /** 부킹 채널 관측 최저가(`fee.market`) — 관측 최저가 카드·비교·계산기에서만 쓴다 */
  marketWeekday: number | null;
  marketWeekend: number | null;
  cart: number | null;
  /** 카트비 청구 단위 — 1인당·팀당·그린피 포함·미확인 */
  cartUnit: CartUnit;
  caddie: number | null;
  caddieNone: boolean;
  /**
   * 그린피 금액이 매겨진 라운드 홀수 — 필드가 없으면 18홀(표준 라운드),
   * `null` 이면 요금표에 홀수 기준이 없어 확인하지 못한 값이다.
   */
  holes: number | null;
}

/**
 * 그린피 금액이 매겨진 라운드 홀수 — `fee.holes`(요약은 `green_fee.holes`)를 읽는다.
 *  - 필드가 없으면 18홀(표준 라운드) 기준이다. 27·36홀 구장도 1라운드는 18홀이다.
 *  - `null` 은 "요금표에 홀수 기준이 없다"는 뜻이라 18홀로 바꾸지 않는다.
 */
function feeHolesOf(fee: { holes?: number | null } | null | undefined): number | null {
  if (!fee) return 18;
  if (fee.holes === null) return null;
  return typeof fee.holes === "number" && Number.isFinite(fee.holes) ? fee.holes : 18;
}

/**
 * 요금 표시 규칙 한 곳 — 상단 `요금 · 예약` 은 **공식 요금표(정가)만** 쓴다.
 * 상단 히어로와 요금 섹션이 같은 함수를 쓰므로 화면 안에서 값이 어긋날 수 없다(F-05).
 *
 *  - `fee.weekday_basis`/`weekend_basis` → `fee.basis` 순서로 읽고,
 *    값이 `market`(또는 “관측·실거래” 문구)이면 공식 정가가 아니므로 **공식 칸에서 뺀다**.
 *    그 값은 `fee.market` 카드가 `관측 최저가`로 따로 보여 주고, 상단에서는 `별도 문의`가 된다.
 *    이렇게 해야 공식 정가 대비 부킹 채널 할인 폭이 보인다.
 *  - 새 베이스라인의 `fee.market` 은 `weekday_min`·`weekday` 둘 다 읽는다.
 */
function isMarketBasis(basis: unknown): boolean {
  if (typeof basis !== "string") return false;
  const v = basis.trim().toLowerCase();
  return v === "market" || v.includes("market") || basis.includes("관측") || basis.includes("실거래");
}

/** `fee.market` 의 주중·주말 최저가 — `*_min` 과 짧은 이름 둘 다 받는다 */
function marketMin(market: FeeMarket | null | undefined, day: "weekday" | "weekend"): number | null {
  if (!market) return null;
  const long = day === "weekday" ? market.weekday_min : market.weekend_min;
  const short = day === "weekday" ? market.weekday : market.weekend;
  const value = long ?? short;
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

function feeView(fee: CourseFee | null | undefined, fallback: CourseIndexItem): FeeView {
  const market = fee?.market ?? null;
  const weekdayOfficial = fee?.weekday ?? null;
  const weekendOfficial = fee?.weekend ?? null;
  // 공식 칸에 들어갈 수 있는 값은 basis 가 market 이 아닌 것만 — 관측 최저가를 정가로 쓰지 않는다
  const weekdayOfficialMarket = isMarketBasis(fee?.weekday_basis ?? fee?.basis);
  const weekendOfficialMarket = isMarketBasis(fee?.weekend_basis ?? fee?.basis);
  const weekdayMarket = marketMin(market, "weekday");
  const weekendMarket = marketMin(market, "weekend");
  const weekday: FeeSlot = weekdayOfficial != null && !weekdayOfficialMarket
    ? { value: weekdayOfficial, source: "official" } : { value: null, source: null };
  const weekend: FeeSlot = weekendOfficial != null && !weekendOfficialMarket
    ? { value: weekendOfficial, source: "official" } : { value: null, source: null };
  // 상세가 비어 있으면 인덱스 요약을 쓰되, 인덱스 basis 가 official 인 값만 공식 칸에 쓴다.
  // basis 가 market 이면 그 값은 관측 최저가라서 상단 정가 자리에 넣지 않는다(아래 관측 최저가 카드가 맡는다).
  if (weekday.value == null && fallback.green_fee?.basis === "official" && fallback.green_fee.weekday != null) {
    weekday.value = fallback.green_fee.weekday;
    weekday.source = "official";
  }
  if (weekend.value == null && fallback.green_fee?.basis === "official" && fallback.green_fee.weekend != null) {
    weekend.value = fallback.green_fee.weekend;
    weekend.source = "official";
  }
  const cartRaw = fee?.cart?.value;
  const cartValue = typeof cartRaw === "number" ? cartRaw : (typeof fallback.cart === "number" ? fallback.cart : null);
  return {
    weekday,
    weekend,
    marketWeekday: weekdayMarket,
    marketWeekend: weekendMarket,
    cart: cartValue,
    cartUnit: normalizeCartUnit(fee?.cart?.unit ?? fallback.cart_unit),
    caddie: fee?.caddie?.value ?? fallback.caddie ?? null,
    caddieNone: fee?.caddie?.none === true,
    // 상세 fee 에 홀수 필드가 없으면 인덱스 요약값으로 보완한다(둘 다 없으면 18홀)
    holes: feeHolesOf(fee && fee.holes !== undefined ? fee : (fallback.green_fee ?? null)),
  };
}

/**
 * 공식 요금표가 없을 때만 쓰는 값 — 비교표·계산기·플래너가 관측 최저가로 계산한다.
 * 화면에는 반드시 `관측 최저` 표기와 함께 내보낸다(상단 정가 카드에는 쓰지 않는다).
 */
function withMarket(slot: FeeSlot, market: number | null): FeeSlot {
  if (slot.value != null) return slot;
  return market != null ? { value: market, source: "market" } : { value: null, source: null };
}

function sourceTag(source: FeeSlot["source"]): string {
  if (source === "official") return `<span class="src-tag src-official">${esc(t("common.official"))}</span>`;
  if (source === "market") return `<span class="src-tag src-market">${esc(t("common.market"))}</span>`;
  return "";
}

/** 카트비 청구 단위 표시 — 1인 기준·팀 기준·그린피 포함·단위 미확인 */
function cartUnitTag(unit: CartUnit): string {
  if (unit === "per_person") return t("common.perPerson");
  if (unit === "per_team") return t("common.perTeam");
  if (unit === "included") return t("common.includedGreen");
  return t("common.unitUnknown");
}

/** 카트비 카드의 기본 설명 — 단위에 맞는 문장 */
function cartUnitNote(unit: CartUnit): string {
  if (unit === "per_person") return t("fee.cartNotePerson");
  if (unit === "included") return t("fee.cartNoteIncluded");
  if (unit === "unknown") return t("fee.cartNoteUnknown");
  return t("fee.cartNote");
}

/**
 * 인원별 플레이 가능 여부 — 데이터 원문을 보수적으로만 읽는다.
 * "불가(3인 이상 가능)"처럼 앞이 불가인 문장은 불가로 두고, 원문을 그대로 병기한다.
 * 해요체로 정리된 "어려워요"도 같은 뜻으로 읽는다(기존 "불가" 표기와 섞여 있다).
 * EN/JP 화면은 번역된 원문을 읽으므로 영어·일본어 상태어도 같은 규칙으로 읽는다.
 */
function playerInfoOf(raw: unknown, tagYes = false): PlayerInfo {
  const text = cleanNote(textOf(raw));
  if (!text) {
    return tagYes ? { state: "yes", text: t("cost.tagTwoPlayer") } : { state: "unknown", text: "" };
  }
  // 먼저 나온 상태어로 판단한다 — "2인 — 어려워요"·"불가(3인 이상 가능)" 모두 불가,
  // "주중 가능(주말 불가)"는 가능. 해요체 "어려워요"도 불가와 같은 뜻으로 읽는다.
  // 영어는 "no extra charge" 같은 문구를 불가로 오해하지 않도록 "no"는 문장 첫머리만 본다.
  const neg = text.search(
    /불가|불허|금지|어려|안\s*돼|안\s*되|불가능|미운영|운영하지\s*않|이용할 수 없|not\s+allowed|not\s+available|unavailable|cannot|can['’]t|불가|不可|できません|できかね|^no\b/i,
  );
  const pos = text.search(/가능|허용|운영|문의|협의|조인|allowed|available|possible|can\s+play|^可|可能/i);
  if (neg >= 0 && (pos < 0 || neg <= pos)) return { state: "no", text };
  if (pos >= 0) {
    return { state: /^가능(?:해요|\.)?$/.test(text.replace(/\s/g, "")) ? "yes" : "conditional", text };
  }
  return { state: "unknown", text };
}

/** 요금·운영 규칙에서 총비용 계산기 모델을 만든다(같은 feeView 결과를 그대로 쓴다) */
function buildCostModel(c: CourseIndexItem, d: CourseDetail, fees: FeeView): CostModel {
  const ops: CourseOps = d.ops ?? {};
  const tags = c.tags ?? "";
  const od = d.fee?.official_detail ?? {};
  return costModelFrom({
    id: c.id,
    name: c.name,
    // 공식 요금표와 관측 최저가를 각각 따로 넘긴다 — 계산기가 그 기준 안에서만 합산한다
    fees: {
      official: { weekday: fees.weekday.value, weekend: fees.weekend.value },
      market: { weekday: fees.marketWeekday, weekend: fees.marketWeekend },
    },
    checkedAt: {
      official: fmtDate(d.fee?.as_of ?? d.fee?.checked_at),
      // 관측 최저가는 관측일 → 요금 확인일 순서로 고른다(같은 수집 회차)
      market: fmtDate(d.fee?.market?.checked_at ?? d.fee?.as_of ?? d.fee?.checked_at),
    },
    feeHoles: fees.holes,
    cart: fees.cart,
    cartUnit: fees.cartUnit,
    cartNote: d.fee?.cart?.note ?? "",
    caddie: fees.caddie,
    caddieNote: d.fee?.caddie?.note ?? "",
    caddieNone: fees.caddieNone,
    players: {
      2: playerInfoOf(ops.two_player?.value, tags.includes("2")),
      3: playerInfoOf(ops.three_player?.value),
      4: { state: "yes", text: "" },
      5: playerInfoOf(ops.five_player?.value),
    },
    greenDetail: od.green_detail ?? null,
    cartDetail: od.cart_detail ?? null,
    note: visibleText(d.fee?.note),
  });
}

async function renderDetail(id: string): Promise<void> {
  const index = getIndex();
  const rawCourse = index.courses.find((c) => c.id === id);
  const view = $<HTMLElement>("#view-detail");
  if (!rawCourse) {
    renderedDetailId = null;
    view.innerHTML = `<div class="page"><div class="state-box" role="alert">
      <span class="state-icon">${icon("alert")}</span>
      <h1 class="state-title">${esc(t("detail.notFoundTitle"))}</h1>
      <p class="state-desc">${esc(t("detail.notFoundDesc"))}</p>
      <a class="btn" href="${esc(state.lastListHash)}">${esc(t("detail.toList"))}</a>
    </div></div>`;
    setTitle(t("title.notFound"));
    return;
  }

  // 구장 JSON 에 i18n.en / i18n.jp 가 있으면 화면 언어로 덮어쓴 사본으로 그린다(없으면 원본 그대로)
  const course = localized(rawCourse, getLang());
  view.innerHTML = detailSkeleton(course.name);
  let detail: CourseDetail | null = null;
  let detailError = false;
  if (course.detail) {
    try {
      detail = localized(await loadJSON<CourseDetail>(`courses/${id}.json`, getIndex().dataset.built_at), getLang());
    } catch (e) {
      console.warn(e);
      detailError = true;
    }
  }
  const cluster = course.cluster ? state.clusters.get(course.cluster) ?? null : null;
  const others: Array<{ name: string; id?: string; holes?: number | null; item?: CourseIndexItem }> = cluster
    ? (cluster.members ?? []).filter((m) => m !== course.name).map((name) => {
        const mc = index.courses.find((c) => c.name === name);
        return mc ? { name, id: mc.id, holes: mc.holes, item: mc } : { name };
      })
    : [];

  const st = statusOf(course.status);
  // 이명은 이름과 같은 것을 공백만 달리해 반복해 넣는다 — 중복은 접어서 보여 준다
  // EN/JP 화면에서는 한국어 이명(검색 보조용)을 그대로 두면 제목 밑이 한국어로 섞여 보인다.
  // 번역이 없는 이명은 라틴 문자만 남긴다 — 검색은 한국어 원본 인덱스로 하므로 영향이 없다.
  const aliasSource = getLang() === "ko"
    ? course.aliases
    : (course.aliases ?? []).filter((a) => !/[가-힣]/.test(a));
  const aliasList = uniqueAliases(course.name, aliasSource);
  // 데이터 원본의 '미확인'은 이용형태 값이 아니다 — 배지·지표에서 뺀다
  const typeLabel = course.type && !UNKNOWN_TEXT.test(course.type) ? membership(course.type) : "";
  const fees = feeView(detail?.fee, course);
  const feeLine = [fees.weekday.value, fees.weekend.value].filter((v): v is number => v != null);
  const feeCheapest = feeLine.length ? Math.min(...feeLine) : null;
  const feeKindLabel = fees.weekend.value != null && feeCheapest === fees.weekend.value ? t("common.weekend") : t("common.weekday");
  // 공식 요금표 없이 관측 최저가만 있는 구장 — 상단은 '별도 문의', 아래 관측 최저가 카드가 가격을 맡는다
  const hasMarketOnly = feeCheapest == null && (fees.marketWeekday != null || fees.marketWeekend != null);

  // 주중·주말 비교가 이 카드의 핵심이라, 한쪽만 확인됐을 때 반대쪽 칸을 지우지 않고
  // '별도 문의'로 남긴다(주중 가격만 덩그러니 남는 문제). 공식 요금표 자체가 없을 때(관측만 있는 구장)도
  // 두 칸을 '별도 문의'로 두어, 아래 관측 최저가 카드와 공식 정가 자리가 섞이지 않게 한다.
  const feeSlots = [
    { label: t("common.weekday"), slot: fees.weekday },
    { label: t("common.weekendHoliday"), slot: fees.weekend },
  ];
  const feeKnownCount = feeSlots.filter((p) => p.slot.value != null).length;
  const feePairs = feeKnownCount === 0
    ? []
    : feeSlots.filter((p) => p.slot.value != null || feeKnownCount <= 1);
  /** 한쪽 요금만 확인됐을 때(또는 공식 요금표가 없을 때) — 비어 있는 칸 아래에 그 이유를 한 줄로 남긴다 */
  const feeAskText = fees.weekday.value != null && fees.weekend.value == null
    ? visibleText(detail?.fee?.weekend_text) || t("fee.askCourseNote")
    : fees.weekend.value != null && fees.weekday.value == null ? t("fee.askCourseNote")
      : hasMarketOnly ? t("fee.officialMissingNote") : "";
  const feeExtras: string[] = [];
  if (fees.cartUnit === "included") feeExtras.push(`${t("fee.cart")} ${t("common.includedGreen")}`);
  else if (fees.cart != null) feeExtras.push(`${t("fee.cart")} ${won(fees.cart)} (${cartUnitTag(fees.cartUnit)})`);
  if (fees.caddieNone) feeExtras.push(t("fee.noCaddie"));
  else if (fees.caddie != null) feeExtras.push(`${t("fee.caddie")} ${won(fees.caddie)} (${t("common.perTeam")})`);
  const hasAnyFee = feeCheapest != null || feeExtras.length > 0;
  // 총비용 계산기·예약 채널·라운드 플래너는 상세 데이터가 있을 때만 만든다.
  // 계산할 그린피(공식 또는 관측)가 하나도 없으면 계산기를 띄우지 않는다 — 전부 '미확인'인 빈 계산기가 된다.
  const hasCostFee = fees.weekday.value != null || fees.weekend.value != null
    || fees.marketWeekday != null || fees.marketWeekend != null;
  const costModel = detail && !detailError && hasCostFee ? buildCostModel(course, detail, fees) : null;
  const channels: Channel[] = bookingChannels(course);
  const cmpOn = isCompared(course.id);
  const favOn = isFavorite(course.id);
  // H2·H3·M1 — 취소 마감·예약 오픈·날씨 계산에 쓰는 값만 추린다(원문은 sections 가 다시 보여 준다)
  const planModel: RoundPlanModel | null = detail && !detailError ? {
    id: course.id,
    name: course.name,
    lat: course.lat ?? detail.master?.lat ?? null,
    lng: course.lng ?? detail.master?.lng ?? null,
    cancel: (detail.cancel?.parsed_cancel ?? null) as ParsedCancel | null,
    open: (detail.cancel?.parsed_open ?? null) as ParsedOpen | null,
    cancelRaw: (() => {
      const cp = detail.cancel?.cancel_policy;
      return visibleText(typeof cp === "string" ? cp : cp ? textOf(cp) : "");
    })(),
    openRaw: detail.cancel?.open_cycle
      ? (isAdmin() ? detail.cancel.open_cycle : publicNote(detail.cancel.open_cycle))
      : "",
    weatherSummary: (detail.cancel?.weather_summary ?? []).slice(0, 2),
    weekdayFee: withMarket(fees.weekday, fees.marketWeekday).value,
    weekendFee: withMarket(fees.weekend, fees.marketWeekend).value,
    asOf: fmtDate(detail.fee?.as_of ?? detail.fee?.checked_at),
  } : null;

  /* 상단 KPI 칸 수 — 6개를 104px 자동 배치에 맡기면 폭에 따라 5+1 로 갈라져 둘째 줄에 하나만 남았다.
     실제 칸 수를 넘겨 화면이 그 수에 맞춰 줄을 나누게 한다(6 → 3×2, 5 → 5×1, 4 → 4×1). */
  const kpiCount = (course.holes ? 1 : 0) + (course.par ? 1 : 0) + (course.length ? 1 : 0)
    + (typeLabel ? 1 : 0) + (course.rating !== undefined ? 1 : 0) + (course.slope?.value != null ? 1 : 0);
  const kpiCols = kpiCount > 1 ? ` data-cols="${kpiCount}"` : "";

  const hero = `
    <div class="detail-crumbs">
      <a class="back" href="${esc(state.lastListHash)}" data-back>${icon("arrow-left")} ${esc(t("detail.back"))}</a>
      <span class="crumb-sep">·</span>
      <span class="crumb-loc">${esc([course.sido, course.sigungu].filter(Boolean).join(" "))}</span>
    </div>

    <section class="detail-hero" aria-labelledby="detail-title">
      <div class="detail-hero-main">
        <div class="detail-badges">
          ${badge(st.tone, st.label)}
          ${course.holes ? badge("neutral", t("filter.holesValue", { n: course.holes })) : ""}
          ${typeLabel ? badge("neutral", typeLabel) : ""}
          ${course.mixed ? badge("info", t("detail.badgeMixed")) : ""}
          ${course.detail ? "" : badge("neutral", t("detail.summaryData"))}
        </div>
        <h1 class="detail-title" id="detail-title" tabindex="-1">${esc(course.name)}</h1>
        ${aliasList.length ? `<p class="detail-alias">${esc(aliasList.join(" · "))}</p>` : ""}
        <p class="detail-meta">
          ${icon("pin")}<span>${esc([course.sido, course.sigungu].filter(Boolean).join(" "))}</span>
          ${detail?.master?.nearest_ic?.name
            ? `<span class="dot" aria-hidden="true">·</span><span>${esc(detail.master.nearest_ic.name)}${detail.master.nearest_ic.distance_km ? ` ${detail.master.nearest_ic.distance_km}km` : ""}</span>`
            : ""}
          <span class="dot" aria-hidden="true">·</span><span class="muted">${esc(t("common.updated"))} ${esc(courseUpdatedAt(detail) || "—")}</span>
        </p>
        ${course.status !== "operating" ? `<div class="callout ${st.tone === "neutral" ? "info" : st.tone}">
          <strong>${icon(st.tone === "danger" ? "alert" : "info")}${esc(st.label)}</strong>${esc(course.status_note || t("detail.unavailableNote"))}
        </div>` : ""}

        <dl class="hero-kpis"${kpiCols}>
          ${course.holes ? `<div class="kpi"><dt>${icon("golf")}${esc(t("detail.kpiHoles"))}</dt><dd class="kpi-num"><b>${course.holes}</b></dd></div>` : ""}
          ${course.par ? `<div class="kpi"><dt>${icon("gauge")}${esc(t("detail.kpiPar"))}</dt><dd class="kpi-num"><b>${course.par}</b></dd></div>` : ""}
          ${course.length ? `<div class="kpi"><dt>${icon("ruler")}${esc(t("detail.kpiLength"))}</dt><dd class="kpi-num"><b>${fmtNum(course.length)}</b><span class="kpi-unit">m</span></dd></div>` : ""}
          ${typeLabel ? `<div class="kpi"><dt>${icon("building")}${esc(t("detail.kpiType"))}</dt><dd class="kpi-text">${esc(typeLabel)}</dd></div>` : ""}
          ${course.rating !== undefined ? `<div class="kpi kpi-rating"><dt>${icon("star")}${esc(t("detail.kpiRating"))}</dt><dd>${ratingBar(course.rating, course.reviews)}</dd></div>` : ""}
          ${course.slope?.value != null ? `<div class="kpi"><dt>${icon("gauge")}${esc(t("course.kgaSlope"))}</dt><dd class="kpi-num" title="${esc(t("detail.slopeBadgeTitle"))}"><b>${esc(String(course.slope.value))}</b></dd></div>` : ""}
        </dl>

        <div class="hero-actions">
          <button class="btn btn-primary" type="button" data-booking-open>${icon("external")}${esc(t("detail.book"))}</button>
          ${course.tel ? `<a class="btn btn-ghost" href="tel:${esc(course.tel.replace(/[^\d+]/g, ""))}">${icon("phone")}${esc(t("detail.call"))}</a>` : ""}
          ${course.homepage ? `<a class="btn btn-ghost" href="${esc(course.homepage)}" target="_blank" rel="noopener noreferrer">${icon("globe")}${esc(t("detail.homepage"))}</a>` : ""}
          ${course.lat != null && course.lng != null
            ? `<a class="btn btn-ghost" href="#/c/${esc(course.id)}#s-loc">${icon("pin")}${esc(t("detail.locTraffic"))}</a>`
            : `<a class="btn btn-ghost" href="#/c/${esc(course.id)}#s-loc">${icon("pin")}${esc(t("detail.directions"))}</a>`}
          <button class="btn btn-ghost${cmpOn ? " is-on" : ""}" type="button" data-cmp="${esc(course.id)}"
            data-cmp-name="${esc(course.name)}" data-cmp-long="1" aria-pressed="${cmpOn}"
            aria-label="${esc(course.name)} ${cmpOn ? t("card.compareRemove") : t("card.compareAdd")}">
            <span class="cmp-toggle-ic" aria-hidden="true">${icon("check")}</span><span class="cmp-toggle-text">${cmpOn ? t("card.compared") : t("card.compare")}</span>
          </button>
          <button class="btn btn-ghost fav-btn${favOn ? " is-on" : ""}" type="button" data-fav="${esc(course.id)}"
            data-fav-name="${esc(course.name)}" aria-pressed="${favOn}">
            <span class="fav-toggle-ic" aria-hidden="true">${icon("star")}</span><span class="fav-toggle-text">${favOn ? t("common.saved") : t("common.save")}</span>
          </button>
        </div>
      </div>

      <aside class="fee-hero${hasAnyFee ? "" : " is-empty"}" aria-label="${esc(t("detail.greenFee"))}">
        <p class="fee-hero-title">${esc(t("detail.greenFee"))} <span>${esc(fees.holes == null
          ? t("detail.greenFeeSubUnknown")
          : t("detail.greenFeeSub", { holes: fees.holes }))}</span></p>
        ${hasAnyFee
          ? `${feeCheapest != null
              ? `<p class="fee-hero-value"><span class="fee-hero-from">${esc(t("detail.feeLow", { day: feeKindLabel }))}</span>${won(feeCheapest)}</p>
            <div class="fee-hero-pair${feePairs.length === 1 ? " is-single" : ""}">
              ${feePairs.map(({ label, slot }) => slot.value != null
                ? `<div><span class="pair-label">${esc(label)}</span><span class="pair-value">${won(slot.value)}</span>${sourceTag(slot.source)}</div>`
                : `<div><span class="pair-label">${esc(label)}</span><span class="pair-value is-ask">${esc(t("fee.askCourse"))}</span></div>`).join("")}
            </div>
            ${feeAskText ? `<p class="fee-hero-note">${esc(feeAskText)}</p>` : ""}`
              : `<p class="fee-hero-none">${esc(hasMarketOnly ? t("fee.officialMissing") : t("detail.feePreparing"))}</p>`}
            ${feeExtras.length ? `<p class="fee-hero-note">${esc(feeExtras.join(" · "))}</p>` : ""}
            <p class="fee-hero-asof">${esc(t("common.updated"))} ${esc(courseUpdatedAt(detail) || "—")}</p>`
          : `<p class="fee-hero-none">${esc(hasMarketOnly ? t("fee.officialMissing") : t("detail.feePreparingCall"))}</p>`}
      </aside>
    </section>

    ${factsHTML(course, detail)}
    ${originalNote() ? `<p class="source-line">${esc(originalNote())}</p>` : ""}

    ${detailError ? `<div class="callout warn" role="alert">
      <strong>${icon("alert")}${esc(t("detail.errorTitle"))}</strong>
      ${esc(t("detail.errorBody"))}
      <button type="button" class="link-btn" id="detail-retry">${esc(t("detail.retry"))}</button>
    </div>` : ""}

    ${!course.detail ? `<section class="section" aria-labelledby="s0">
      <h2 id="s0">${iconTile("info", "blue", "sm")}${esc(t("detail.basicTitle"))}</h2>
      <div class="section-body">
        <div class="callout">
          <strong>${icon("info")}${esc(t("detail.basicOnlyTitle"))}</strong>
          ${esc(t("detail.basicOnlyBody"))}
        </div>
      </div>
    </section>` : ""}`;

  const built = detail && !detailError ? sections(detail, course, others, { costModel, channels, planModel }) : null;
  const nav = built ? sectionNav(course, built.visible) : "";
  view.innerHTML = `<div class="detail">${hero}${nav}${built?.html ?? ""}</div>`;
  renderedDetailId = id;
  pushRecent(id);
  setTitle(`${course.name} — CourseBrief`);

  const calcSlot = view.querySelector<HTMLElement>("#cost-calc");
  if (calcSlot && costModel) mountCostCard(calcSlot, costModel);
  // L2 — 그린피 추이(스냅샷). 요금 파일이 없으면 자리를 비운다
  mountHistory(view.querySelector<HTMLElement>("#fee-history"), CONFIG.dataBase, course.id);
  const planSlot = view.querySelector<HTMLElement>("#round-plan");
  if (planSlot && planModel) mountRoundPlan(planSlot, planModel);
  wireBookingActions(view, course, channels);
  syncCompareToggles(view);
  syncFavToggles(view);

  document.querySelector<HTMLButtonElement>("#detail-retry")?.addEventListener("click", () => {
    renderedDetailId = null;
    void renderDetail(id);
  });
  setupSectionSpy();
  const section = currentSectionAnchor();
  if (section) {
    requestAnimationFrame(() => scrollToSection(section));
  } else {
    window.scrollTo({ top: 0 });
  }
}

function detailSkeleton(name: string): string {
  return `<div class="detail">
    <div class="detail-crumbs"><a class="back" href="${esc(state.lastListHash)}" data-back>${icon("arrow-left")} ${esc(t("detail.back"))}</a></div>
    <div class="detail-hero"><div class="detail-hero-main">
      <h1 class="detail-title">${esc(name)}</h1>
      <p class="detail-meta"><span class="muted">${esc(t("detail.loading"))}</span></p>
      <div class="skel-line w70"></div><div class="skel-line w55"></div><div class="skel-line w40"></div>
    </div></div>
    <p class="sr-only" role="status">${esc(t("detail.loadingDetail"))}</p>
  </div>`;
}

function factsHTML(c: CourseIndexItem, d: CourseDetail | null): string {
  const m = d?.master;
  const rows: Array<[string, string]> = [];
  const road = m?.address_road ?? m?.address ?? c.address_road;
  if (road) rows.push([t("loc.road"), esc(road)]);
  else if (m?.address_flag === "road_unassigned" || c.address_flag === "road_unassigned") rows.push([t("loc.road"), esc(t("loc.roadUnassigned"))]);
  const lotAddr = m?.address_lot ?? c.address_lot;
  if (lotAddr) rows.push([t("loc.lot"), esc(lotAddr)]);
  if (m?.opened) rows.push([t("facts.opened"), esc(m.opened)]);
  if (m?.area_sqm) rows.push([t("facts.area"), `${fmtNum(m.area_sqm)}㎡ (${fmtNum(Math.round(m.area_sqm / 3.3058))}평)`]);
  if (m?.operators?.length) {
    const operators = m.operators.filter((o) => !UNKNOWN_TEXT.test(textOf(o)));
    if (operators.length) rows.push([t("facts.operators"), esc(operators.join(", "))]);
  }
  if (m?.designer) rows.push([t("facts.designer"), esc(textOf(m.designer))]);
  if (m?.nearest_ic?.name) {
    rows.push([t("facts.ic"), `${esc(m.nearest_ic.name)}${m.nearest_ic.distance_km ? ` · ${m.nearest_ic.distance_km}km` : ""}`]);
  }
  if (c.tel) rows.push([t("facts.tel"), `<a class="link" href="tel:${esc(c.tel.replace(/[^\d+]/g, ""))}">${esc(c.tel)}</a>`]);
  if (c.homepage) {
    rows.push([t("facts.homepage"), `<a class="link" href="${esc(c.homepage)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(c.homepage))}</a>`]);
  }
  if (c.lat != null && c.lng != null) {
    rows.push([t("facts.coord"), `<a class="link" href="https://www.google.com/maps?q=${c.lat},${c.lng}" target="_blank" rel="noopener noreferrer">${c.lat.toFixed(4)}, ${c.lng.toFixed(4)}</a>`]);
  }
  if (!rows.length) return "";
  return `<dl class="facts">${rows.map(([k, v]) => `<div class="fact"><dt>${esc(k)}</dt><dd>${v}</dd></div>`).join("")}</dl>`;
}

function sectionNav(c: CourseIndexItem, visible: { s3: boolean; s4: boolean; s6: boolean }): string {
  // 숨긴 섹션은 pill 에도 넣지 않는다. 번호는 화면 순서대로 다시 매기고,
  // 섹션 id(s3·s4…)는 기존 앵커 링크(#/c/{id}#s3)를 깨지 않도록 그대로 둔다.
  const items: Array<[string, string, string]> = [
    ["s1", "01", t("sec.fee")], ["s2", "02", t("sec.course")], ["s-loc", "03", t("sec.loc")],
    ...(visible.s3 ? [["s3", "04", t("sec.ops")]] as Array<[string, string, string]> : []),
    ...(visible.s4 ? [["s4", "05", t("sec.facility")]] as Array<[string, string, string]> : []),
    ["s5", "06", t("sec.notice")],
    ...(visible.s6 ? [["s6", "07", t("sec.cluster")]] as Array<[string, string, string]> : []),
    ["s7", "08", t("sec.rental")], ["s8", "09", t("sec.data")],
  ];
  return `<nav class="section-nav" aria-label="${esc(t("detail.sectionNavAria"))}">
    <div class="section-nav-inner">
      ${items.map(([id, num, label]) => `<a href="#/c/${esc(c.id)}#${id}" data-sec="${id}"><span class="sec-i">${num}</span>${label}</a>`).join("")}
    </div>
    <span class="section-nav-fade" aria-hidden="true"></span>
  </nav>`;
}

function setupSectionSpy(): void {
  sectionObserver?.disconnect();
  sectionObserver = null;
  const nav = document.querySelector<HTMLElement>(".section-nav");
  if (!nav) return;
  const links = [...nav.querySelectorAll<HTMLAnchorElement>("a[data-sec]")];
  const sections = links.map((a) => document.getElementById(a.dataset.sec ?? "")).filter((el): el is HTMLElement => el !== null);
  if (!sections.length) return;
  const setCurrent = (id: string): void => {
    for (const a of links) {
      if (a.dataset.sec === id) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    }
  };
  sectionObserver = new IntersectionObserver((entries) => {
    const visible = entries.filter((e) => e.isIntersecting)
      .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
    if (visible.length) setCurrent(visible[0].target.id);
  }, { rootMargin: "-150px 0px -55% 0px", threshold: 0 });
  for (const s of sections) sectionObserver.observe(s);
  setCurrent(sections[0].id);
}

function currentSectionAnchor(): string {
  const raw = location.hash.replace(/^#/, "");
  const at = raw.indexOf("#");
  return at >= 0 ? raw.slice(at + 1) : "";
}

function scrollToSection(section: string): void {
  const target = document.getElementById(section);
  if (!target) return;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  target.scrollIntoView({ block: "start", behavior: reduce ? "auto" : "smooth" });
  const nav = document.querySelector<HTMLAnchorElement>(`.section-nav a[data-sec="${section}"]`);
  nav?.setAttribute("aria-current", "true");
}

function shortUrl(u: string): string {
  try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return u; }
}

/**
 * 이명 목록에서 이름·앞선 이명과 같은 것(공백·대소문자만 다른 표기)을 접는다.
 * 데이터에 '에덴밸리CC'와 '에덴밸리 CC'가 같이 들어 있어 같은 이름이 두 번 보이는 것을 막는다.
 */
function uniqueAliases(name: string, aliases: string[] | null | undefined): string[] {
  const key = (v: string): string => v.replace(/[\s·.,]/g, "").toLowerCase();
  const seen = new Set<string>([key(name)]);
  const out: string[] = [];
  for (const raw of aliases ?? []) {
    const alias = raw.trim();
    const k = key(alias);
    if (!k || seen.has(k)) continue;
    seen.add(k);
    out.push(alias);
  }
  return out.slice(0, 5);
}

/**
 * 값 하나를 화면에 낼 수 있는지 판단한다.
 * - null·빈 값: 없음
 * - '미확인'이 섞인 원문: 일반 화면에서는 버리고, 관리자에게는 근거로 남긴다
 */
function valCell(v: unknown): string | null {
  if (isMissing(v)) return null;
  // 참·거짓은 그 자체가 확인된 값이다(예: 클럽 대여 가능 여부)
  if (typeof v === "boolean") return v ? t("common.yes") : t("common.no");
  const text = textOf(v).trim();
  if (!text || text === "미확인") return null;
  if (!isAdmin() && INTERNAL_NOTE.test(text)) return null;
  return isAdmin() ? text : publicNote(text);
}

/**
 * '미확인'이 섞인 문장에서 확인된 조각만 남긴다.
 * - 괄호 안이 미확인이거나 수집 상태 메모(접속 차단·수집 실패 등)면 괄호째 빼고
 *   ("Mountain 코스 등(코스명 일부 미확인)" → "Mountain 코스 등")
 * - 남은 문장은 괄호 밖 구분자( — · , → )에서만 나눠 미확인이 섞인 조각을 버린다.
 *   괄호 안 쉼표로 쪼개면 "홈페이지 접속 차단)" 같은 뒷조각이 남으므로, 괄호 깊이를 보고 자른다.
 */
function stripInternalParens(text: string): string {
  let out = text;
  for (let i = 0; i < 3; i += 1) {
    const next = out.replace(/\s*\(([^()]*)\)/g, (m: string, inner: string) => (INTERNAL_NOTE.test(inner) ? "" : m));
    if (next === out) break;
    out = next;
  }
  return out.trim();
}

/** 괄호 밖에서만 구분자로 나눈다 */
function splitTopLevel(text: string): string[] {
  const parts: string[] = [];
  let buf = "";
  let depth = 0;
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === "(" || ch === "（") depth += 1;
    const isSep = depth === 0 && (ch === "," || ch === "·" || ch === "—" || ch === "–" || ch === "→");
    if (isSep) {
      parts.push(buf);
      buf = "";
      while (text[i + 1] === " ") i += 1;
      continue;
    }
    if (ch === ")" || ch === "）") depth = Math.max(0, depth - 1);
    buf += ch;
  }
  parts.push(buf);
  return parts.map((s) => s.trim()).filter(Boolean);
}

function confirmedSegments(text: string): string {
  const withoutParen = stripInternalParens(text);
  if (!INTERNAL_NOTE.test(withoutParen)) return withoutParen;
  // 괄호 안 수집 메모를 걷어낸 뒤에도 미확인·수집 메모가 남으면, 값으로 쓸 수 있는 조각만 남긴다.
  // 남는 조각이 없으면 빈 문자열 — 호출부가 그 문장을 통째로 숨긴다.
  return splitTopLevel(withoutParen)
    .filter((s) => !INTERNAL_NOTE.test(s))
    .join(" · ");
}

/** 문자열이 아닌 값(`{ value: … }` 객체 등)이 데이터에 섞여 들어와도 화면 문장으로 읽는다 */
function asText(text: unknown): string {
  if (typeof text === "string") return text;
  if (typeof text === "number") return String(text);
  if (text && typeof text === "object") {
    const o = text as Record<string, unknown>;
    if (typeof o.value === "string") return o.value;
    if (typeof o.value === "number") return String(o.value);
    if (typeof o.text === "string") return o.text;
    if (typeof o.note === "string") return o.note;
  }
  return "";
}

/** 문장형 값(공지 요약·메모 등) — 일반 화면에서는 미확인·수집 상태 메모가 섞인 문장을 값으로 쓰지 않는다 */
function visibleText(text: unknown): string {
  const raw = asText(text);
  if (!raw.trim()) return "";
  if (!isAdmin()) {
    const kept = INTERNAL_NOTE.test(raw) ? confirmedSegments(raw) : raw.trim();
    return kept ? publicNote(kept) : "";
  }
  return raw;
}

const SOURCE_NAMES: Array<[RegExp, string]> = [
  [/카카오골프예약|카카오\s*골프예약/g, "온라인 예약"],
  [/그린피가이드/g, "공개 요금 정보"],
  [/스마트스코어/g, "공개 예약 채널"],
  [/티픽/gi, "공개 예약 채널"],
];

/**
 * 수집 출처 라벨·확인일 메타 표기. 데이터 단계에서 걷어내지만, 새 수집분에 섞여 들어와도
 * 일반 화면에는 나가지 않도록 렌더링 직전에 한 번 더 지운다.
 * (예: "카카오골프예약 '골프장에서 알립니다'(2026-11-27 확인): 내용" → "내용")
 */
const SOURCE_META: RegExp[] = [
  /카카오골프예약\s*['"‘’“”]\s*골프장에서\s*알립니다\s*['"‘’“”]\s*(?:\([^()]*\))?\s*[:：]\s*/g,
  /카카오골프예약\s*['"‘’“”]\s*골프장에서\s*알립니다\s*['"‘’“”]\s*(?:\([^()]*\))?\s*/g,
  /\[\s*카카오[^\]]*?안내\s*\]\s*/g,
  /\s*\([^()]*\d{4}-\d{2}-\d{2}[^()]*?(?:확인|기준)[^()]*?\)/g,
  /\d{4}-\d{2}-\d{2}\s*(?:확인|기준)\s*[:：]\s*/g,
  /\d{4}-\d{2}-\d{2}\s*(?:확인|기준)\s*(?:시|당시)\s*/g,
  /\d{4}-\d{2}-\d{2}\s*(?:확인|기준)/g,
];

/** 제목·문장에 남는 장식용 기호(공지 원문의 ★ ▣ ※ 등) — 데이터 단계에서 지우고 한 번 더 방어한다 */
const DECOR_CHARS = /[★☆♥♡■□◆◇▶◀●○◎※▤▥▦▧▨▩♣♠]/g;

function publicNote(text: string): string {
  let out = text.replace(DECOR_CHARS, " ");
  for (const re of SOURCE_META) out = out.replace(re, "");
  for (const [re, to] of SOURCE_NAMES) out = out.replace(re, to);
  return out.replace(/[ \t]{2,}/g, " ").replace(/\(\s*\)/g, "").trim();
}

function evidenceDetails(evidence: unknown, label?: string): string {
  // 원문 근거 인용은 수집·검증 흔적이라 관리자 모드에서만 렌더링한다(DOM 에도 넣지 않는다)
  if (!isAdmin()) return "";
  const arr: unknown[] = Array.isArray(evidence) ? evidence.filter(Boolean).slice(0, 3) : [];
  if (!arr.length) return "";
  return `<details class="ev"><summary>${esc(label)} ${arr.length}건</summary><ul>${arr
    .map((e) => `<li>${esc(String(e).slice(0, 220))}</li>`).join("")}</ul></details>`;
}

interface BriefLines { lead: string; items: string[] }

/**
 * 공지 요약·알림 본문은 "• 항목"이 줄바꿈으로 이어진 형태다.
 * esc() 만 하면 줄바꿈이 사라져 한 덩어리 줄글로 붙으므로, 첫 줄은 리드 문장,
 * "•"로 시작하는 줄은 목록 항목으로 나눈다(첫 줄이 불릿이면 전부 목록).
 */
function briefLines(text: unknown): BriefLines {
  const lead: string[] = [];
  const items: string[] = [];
  for (const raw of asText(text).split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    const isBullet = /^[•·▪●○\u2022]\s*/.test(line);
    const body = line.replace(/^[•·▪●○\u2022]\s*/, "").trim();
    if (!body) continue;
    if (isBullet || items.length) items.push(body);
    else lead.push(body);
  }
  return { lead: lead.join(" "), items };
}

function briefBodyHTML(text: unknown): string {
  const { lead, items } = briefLines(text);
  if (!lead && !items.length) return "";
  return `${lead ? `<p class="brief-lead">${esc(lead)}</p>` : ""}${
    items.length ? `<ul class="brief-list" role="list">${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>` : ""}`;
}

/** 문장 안의 "12-28"·"12/28"·"12월 28일" 표기를 월-일 집합으로 뽑는다 */
function monthDayTokens(text: string): Set<string> {
  const out = new Set<string>();
  const add = (m: string, d: string) => out.add(`${Number(m)}-${Number(d)}`);
  // "2026.12.28" 같은 전체 날짜를 먼저 소비해야 "26-12" 같은 엉뚱한 토큰이 생기지 않는다
  const rest = text.replace(/(\d{4})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})/g,
    (_m: string, _y: string, mo: string, d: string) => { add(mo, d); return " "; });
  for (const m of rest.matchAll(/(\d{1,2})\s*[./-]\s*(\d{1,2})/g)) add(m[1], m[2]);
  for (const m of rest.matchAll(/(\d{1,2})\s*월\s*(\d{1,2})\s*일/g)) add(m[1], m[2]);
  return out;
}

/**
 * alert.period 가 본문(summary·detail)에 이미 적힌 기간을 한 번 더 찍지 않는다.
 * 예: summary "동계휴장 확정 (2026.12.21~2027.02.25)" + period 2026-12-21~2027-02-25 → 중복
 */
function periodAlreadyIn(period: AlertPeriod | string | null | undefined, text: string): boolean {
  if (!period || typeof period === "string") return false;
  const bounds = [period.from, period.to, period.reopen].filter((v): v is string => Boolean(v));
  if (!bounds.length) return false;
  const have = monthDayTokens(text);
  return bounds.every((b) => {
    const m = /(\d{1,2})\s*[./-]\s*(\d{1,2})\s*$/.exec(b.replaceAll("-", "."));
    return m ? have.has(`${Number(m[1])}-${Number(m[2])}`) : false;
  });
}

function periodText(period: AlertPeriod | string | null | undefined): string {
  if (!period) return "";
  if (typeof period === "string") return period;
  const { from, to, reopen } = period;
  // 화면에는 ISO(`YYYY-MM-DD`)를 그대로 찍지 않는다 — 요금·공지 날짜와 같은 `YYYY.MM.DD`로 맞춘다(2026-12-07).
  const f = fmtDate(from);
  const tt = fmtDate(to);
  const r = fmtDate(reopen);
  if (f && tt) return f === tt ? f : `${f} ~ ${tt}`;
  if (f && r) return t("period.reopen", { from: f, date: r });
  if (f) return `${f} ~`;
  if (tt) return `~ ${tt}`;
  if (r) return t("period.reopenOnly", { date: r });
  return "";
}

/* ---------------- 상세 영역 ---------------- */

function toneOf(value: string, invert = false): { tone: "ok" | "warn" | "danger" | "info"; label: string } {
  // 휴장일처럼 '없음'이 좋은 뜻인 항목은 뒤집어 읽는다
  if (invert && /없음|연중무휴|무휴/.test(value)) return { tone: "ok", label: t("tone.allYear") };
  if (/불가|불허|미운영|금지|없음|어려|어렵/.test(value)) return { tone: "danger", label: t("common.no") };
  if (/조건|문의|별도|유료|일부|한정|추가|필요|주의/.test(value)) return { tone: "warn", label: t("common.conditional") };
  if (/가능|운영|있음|허용|제공/.test(value)) return { tone: "ok", label: t("common.yes") };
  return { tone: "info", label: t("common.info") };
}

/**
 * 티샷 매트 값은 "어려워요 — 매트가 없는 티박스예요" 처럼 **난이도 낱말**로 시작한다.
 * 라벨(`티샷 매트`)은 "매트를 쓸 수 있는가"를 묻는데 값은 "어려운가"로 답해 읽는 축이 어긋났다
 * (2026-12-05 제보). 난이도 낱말은 상태 배지(매트 없음·일부 홀·전 홀)로 옮기고 설명만 남긴다.
 */
function matFact(raw: string): { value: string; tone: "ok" | "warn" | "danger" | "info"; label: string } {
  const body = raw.trim().replace(/^(?:어려워요|어렵|쉬워요|쉬움|보통|불가|가능)\s*[—–\-:]\s*/, "");
  if (/불가|미운영|불허|없|미설치/.test(body)) return { value: body, tone: "danger", label: t("prep.matNone") };
  if (/일부|파3|한정|조건/.test(body)) return { value: body, tone: "warn", label: t("prep.matSome") };
  if (/전\s?홀|전홀|모든|전부|전\s?코스/.test(body)) return { value: body, tone: "ok", label: t("prep.matAll") };
  if (/운영|있|가능|사용/.test(body)) return { value: body, tone: "ok", label: t("prep.matYes") };
  return { value: body, tone: "info", label: t("common.info") };
}

function tile(iconName: IconName, label: string, value: string, opts: { tone?: "ok" | "warn" | "danger" | "info"; badgeText?: string } = {}): string {
  const tone = opts.tone ?? "info";
  // 값이 라벨을 그대로 되풀이하면(`연습장 → 연습장`) 타일 상태 표기로 접는다 — 데이터에서 이미 정리하지만 새 수집분도 같은 규칙으로 보이게
  const norm = (s: string): string => s.replace(/[\s·]/g, "");
  const shown = norm(value) === norm(label) ? t("common.operating") : value;
  return `<div class="tile tone-${tone}">
    <span class="tile-icon">${iconDuo(iconName)}</span>
    <div class="tile-body">
      <span class="tile-label">${esc(label)}</span>
      <span class="tile-value">${esc(shown)}</span>
    </div>
    ${opts.badgeText ? `<span class="tile-badge tone-${tone}">${esc(opts.badgeText)}</span>` : ""}
  </div>`;
}

/** 제목이 클럽 상품명이거나 게시판 머리글인 공지 — 운영 공지와 분리한다(F-11) */
const PRODUCT_NOTICE = /(xxio|젝시오|mizuno|미즈노|honma|혼마|titleist|타이틀리스트|\bping\b|pxg|callaway|캘러웨이|taylormade|테일러메이드|cleveland|클리블랜드|odyssey|오디세이|scotty|스카티|cobra|코브라|bridgestone|브릿지스톤|srixon|스릭슨|vokey|보키|드라이버|아이언|웨지|퍼터|풀세트|클럽세트|\biron\b|\bwedge\b|\bdriver\b|\bputter\b)/i;
const JUNK_NOTICE = /^(관리자|작성자|등록일|제목)/;

interface NoticeView {
  title: string;
  date: string;
  url: string | null;
}

function splitNotices(items: Array<{ title?: string; date?: string | null; url?: string | null }>): { real: NoticeView[]; products: NoticeView[] } {
  const real: NoticeView[] = [];
  const products: NoticeView[] = [];
  for (const it of items) {
    const title = (it.title ?? "").trim();
    if (title.length < 4 || JUNK_NOTICE.test(title)) continue;
    const entry: NoticeView = {
      title,
      date: fmtDate(it.date),
      url: typeof it.url === "string" && /^https?:/.test(it.url) ? it.url : null,
    };
    if (PRODUCT_NOTICE.test(title)) products.push(entry);
    else real.push(entry);
  }
  return { real, products };
}

function cancelTimeline(text: string): string {
  // 데이터 문구가 "주중 3일 전 / 주말 4일 전"과 "평일·주말 모두 7일 전" 두 형태를 쓴다 — 둘 다 읽는다
  const FREE_DAY = (label: string): RegExp => new RegExp(`(?:${label})[^0-9]{0,10}(\\d+)\\s*일\\s*전`);
  const both = /(?:모두|공통|동일)[^0-9]{0,10}(\d+)\s*일\s*전/.exec(text);
  const wdRaw = FREE_DAY("주중|평일").exec(text)?.[1] ?? both?.[1];
  const weRaw = FREE_DAY("주말|공휴일").exec(text)?.[1] ?? both?.[1];
  if (!wdRaw && !weRaw) return "";
  const row = (label: string, days: number): string => {
    const pct = Math.max(6, Math.min(96, ((7 - days) / 7) * 100));
    return `<div class="penalty-row">
      <span class="penalty-label">${esc(label)}</span>
      <div class="penalty-track" role="img" aria-label="${esc(t("fee.cancelRowAria", { label, n: days }))}">
        <span class="penalty-free" style="width:${pct.toFixed(1)}%"></span>
        <span class="penalty-mark" style="left:${pct.toFixed(1)}%"><b>D-${days}</b></span>
      </div>
      <span class="penalty-note">${esc(t("fee.cancelFreeUntil", { n: days }))}</span>
    </div>`;
  };
  return `<div class="penalty">
    <div class="penalty-legend"><span><i class="lg-free"></i>${esc(t("fee.cancelFree"))}</span><span><i class="lg-fee"></i>${esc(t("fee.cancelPenalty"))}</span><span class="muted">${esc(t("fee.cancelBasis"))}</span></div>
    ${wdRaw ? row(t("common.weekday"), Number(wdRaw)) : ""}
    ${weRaw ? row(t("common.weekend"), Number(weRaw)) : ""}
  </div>`;
}

function sections(d: CourseDetail, c: CourseIndexItem, others: Array<{ name: string; id?: string; holes?: number | null; item?: CourseIndexItem }>, extra: { costModel: CostModel | null; channels: Channel[]; planModel: RoundPlanModel | null }): { html: string; visible: { s3: boolean; s4: boolean; s6: boolean } } {
  const m = d.master ?? {};
  const co: CourseSpec = d.course ?? {};
  const fee = d.fee ?? {};
  const cancel: CancelInfo = d.cancel ?? {};
  const ops: CourseOps = d.ops ?? {};
  const fac: CourseFacilities = d.facilities ?? {};
  const br = d.briefing ?? {};
  const rt = d.rental ?? {};
  const cov = d.coverage ?? {};
  const fees = feeView(fee, c);

  /* 01 요금 & 예약 — 값이 있는 요금 항목만 카드로 만든다 */
  const unavailable = c.status === "closed" || c.status === "suspended";
  const asOf = fee.as_of || fee.checked_at;
  const asOfAge = daysSince(asOf);
  const asOfStale = asOfAge != null && asOfAge > 90;
  const staleNote = asOfStale ? `<span class="stale-inline">${esc(t("fee.staleInline", { n: asOfAge }))}</span>` : "";
  const cancelPolicy = cancel.cancel_policy;
  const cancelText = visibleText(typeof cancelPolicy === "string" ? cancelPolicy : cancelPolicy ? textOf(cancelPolicy) : "");
  const timeline = cancelText ? cancelTimeline(cancelText) : "";
  /** 요금 카드 한 줄 — 기준 홀수를 붙인다(미확인이면 홀수를 빼고 '1인'만) */
  const feeDayNote = (day: "weekday" | "weekend", holes: number | null): string => {
    if (day === "weekday") {
      return holes == null ? t("fee.weekdayNoteUnknown") : t("fee.weekdayNote", { holes });
    }
    return holes == null ? t("fee.weekendNoteUnknown") : t("fee.weekendNote", { holes });
  };
  const feeCard = (label: string, slot: FeeSlot, note: string, ask = false): string => {
    if (slot.value == null && !ask) return "";
    return `<div class="fee-card${slot.value == null ? " is-ask" : ""}">
      <div class="fee-card-top"><span class="fee-card-label">${esc(label)}</span>${sourceTag(slot.source)}</div>
      <div class="fee-card-value${slot.value == null ? " is-ask" : ""}">${slot.value == null ? esc(t("fee.askCourse")) : won(slot.value)}</div>
      <div class="fee-card-note">${esc(note)}</div>
    </div>`;
  };
  const cartUnit = fees.cartUnit;
  const cartKnown = fees.cart != null || cartUnit === "included";
  const cartCard = !cartKnown ? "" : `<div class="fee-card">
      <div class="fee-card-top"><span class="fee-card-label">${esc(t("fee.cart"))}</span><span class="src-tag src-neutral">${esc(cartUnitTag(cartUnit))}</span></div>
      <div class="fee-card-value">${cartUnit === "included" ? esc(t("common.includedGreen")) : won(fees.cart)}</div>
      <div class="fee-card-note">${esc(visibleText(fee.cart?.note) || cartUnitNote(cartUnit))}</div>
    </div>`;
  const caddieCard = fees.caddie == null && !fees.caddieNone ? "" : `<div class="fee-card">
      <div class="fee-card-top"><span class="fee-card-label">${esc(t("fee.caddie"))}</span><span class="src-tag src-neutral">${esc(t("common.perTeam"))}</span></div>
      <div class="fee-card-value">${fees.caddieNone ? esc(t("fee.noCaddie")) : won(fees.caddie)}</div>
      <div class="fee-card-note">${esc(visibleText(fee.caddie?.note) || t("fee.caddieNote"))}</div>
    </div>`;
  // 한쪽 요금만 확인됐을 때는 반대쪽 카드도 '별도 문의'로 남긴다 — 주중·주말 비교 틀 유지
  // 공식 요금표가 아예 없고 관측 최저가만 있는 구장도 두 칸을 '별도 문의'로 둔다(정가 자리에 관측값을 넣지 않는다)
  const noOfficialFee = fees.weekday.value == null && fees.weekend.value == null;
  const hasMarketFee = fees.marketWeekday != null || fees.marketWeekend != null;
  const weekendAsk = (fees.weekday.value != null && fees.weekend.value == null) || (noOfficialFee && hasMarketFee);
  const weekdayAsk = (fees.weekend.value != null && fees.weekday.value == null) || (noOfficialFee && hasMarketFee);
  const weekendAskNote = (noOfficialFee && hasMarketFee ? t("fee.officialMissingNote") : visibleText(fee.weekend_text)) || t("fee.askCourseNote");
  const weekdayAskNote = noOfficialFee && hasMarketFee ? t("fee.officialMissingNote") : t("fee.askCourseNote");
  const feeCardList = [
    feeCard(t("common.weekday"), fees.weekday, weekdayAsk ? weekdayAskNote : feeDayNote("weekday", fees.holes), weekdayAsk),
    feeCard(t("common.weekendHoliday"), fees.weekend, weekendAsk ? weekendAskNote : feeDayNote("weekend", fees.holes), weekendAsk),
    cartCard,
    caddieCard,
  ].filter(Boolean);
  const feeCardsHTML = feeCardList.length
    ? `<div class="fee-cards${feeCardList.length === 1 ? " is-single" : ""}">${feeCardList.join("")}</div>`
    : `<div class="callout">${esc(t("detail.feePreparingCall"))}</div>`;

  const tableHTML = (() => {
    const rows = (fee.official_table?.rows ?? []).filter((r) => r && (r.value || r.amounts?.length));
    if (!rows.length) return "";
    const groups: Array<{ sec: string; rows: FeeTableRow[] }> = [];
    for (const r of rows) {
      const sec = (r.section || t("fee.sectionDefault")).trim();
      let g = groups.find((x) => x.sec === sec);
      if (!g) { g = { sec, rows: [] }; groups.push(g); }
      const key = `${r.label || ""}|${r.value || ""}`;
      if (!g.rows.some((x) => `${x.label || ""}|${x.value || ""}` === key)) g.rows.push(r);
    }
    const body = groups.map((g) =>
      `<tr class="group"><th scope="colgroup" colspan="2">${esc(g.sec === "구분" ? t("fee.tableCategory") : g.sec)}</th></tr>` +
      g.rows.map((r) => `<tr><td>${esc(r.label && r.label !== g.sec ? r.label : "")}</td><td class="num">${esc(r.value || (r.amounts?.length ? r.amounts.map((a) => won(a)).join(" · ") : "—"))}</td></tr>`).join("")).join("");
    const table = `<div class="table-wrap"><table class="fee-table"><thead class="sr-only"><tr><th scope="col">${esc(t("fee.tableCategory"))}</th><th scope="col">${esc(t("fee.tableAmount"))}</th></tr></thead><tbody>${body}</tbody></table></div>`;
    if (groups.length > 2 || rows.length > 8) {
      return `<details class="more-box"><summary>${esc(t("fee.tableMore", { n: rows.length }))}</summary>${table}</details>`;
    }
    return table;
  })();

  const od = fee.official_detail ?? {};
  const detailRow = (label: string, v: unknown): [string, string] | null => {
    const t = valCell(v);
    return t ? [label, esc(t)] : null;
  };
  const detailRows = [
    detailRow(t("fee.greenDetail"), od.green_detail),
    detailRow(t("fee.cartDetail"), od.cart_detail),
    detailRow(t("fee.caddieDetail"), od.caddie_detail),
    detailRow(t("fee.facilityFee"), od.facility_fee),
    detailRow(t("fee.clubRental"), od.rental),
  ].filter((x): x is [string, string] => x !== null);

  const member = fee.member;
  const market = fee.market;
  // 9홀 코스는 공식 요금표와 예약 채널 관측가의 홀 기준이 다를 수 있어(9홀 단품·18홀 2회)
  // 금액 차이를 단정하지 않는다 — 두 값을 보여 주고 기준이 다를 수 있다는 한 줄만 붙인다(2026-12-07).
  const nineHoleCourse = c.holes === 9;

  /**
   * 관측 최저가(fee.market) — 공식 요금표와 **나란히** 비교할 수 있는 카드.
   * 출처 이름·출처 링크는 수집 경로라서 관리자 모드에서만 보여 준다(일반 화면은 확인일만).
   * 공식 값은 `fees.*.source === "official"` 일 때만 대비 문구를 만들고,
   * 관측일은 market.checked_at → fee.checked_at → fee.as_of 순서로 고른다(같은 수집 회차).
   */
  const marketBlock = (() => {
    if (!market) return "";
    const wd = marketMin(market, "weekday");
    const we = marketMin(market, "weekend");
    const observedDate = fmtDate(market.checked_at ?? fee.checked_at ?? fee.as_of);
    const meta = [
      isAdmin() && market.source ? t("fee.marketSourceLabel", { source: market.source }) : "",
      observedDate ? t("fee.marketChecked", { date: observedDate }) : "",
    ].filter(Boolean).join(" · ");
    const url = isAdmin() && market.url
      ? `<p class="market-meta"><a class="link" href="${esc(market.url)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(market.url))}</a></p>`
      : "";

    // 값이 없고 사유(note)만 있는 구장(회원제·폐업 등) — 숫자 칸 없이 사유만 깔끔하게 적는다
    if (wd == null && we == null) {
      const reason = visibleText(market.note);
      if (!reason) return "";
      return `<div class="market-card is-note">
        <div class="market-head">
          <h3 class="market-title">${icon("chart")}${esc(t("fee.marketTitle"))}</h3>
          <span class="src-tag src-market">${esc(t("fee.marketNoObserved"))}</span>
        </div>
        <p class="market-desc">${esc(reason)}</p>
        ${meta ? `<p class="market-meta">${esc(meta)}</p>` : ""}
        ${url}
      </div>`;
    }

    const cell = (label: string, value: number | null, official: FeeSlot): string => {
      if (value == null) {
        return `<div class="market-cell is-empty">
          <span class="market-k">${esc(label)}</span>
          <b class="market-v">${esc(t("fee.marketNoObserved"))}</b>
        </div>`;
      }
      const diff = !nineHoleCourse && official.value != null && official.source === "official" ? official.value - value : null;
      const delta = diff == null ? ""
        : diff > 0 ? t("fee.marketLower", { diff: won(diff) })
          : diff < 0 ? t("fee.marketHigher", { diff: won(-diff) })
            : t("fee.marketSame");
      return `<div class="market-cell">
        <span class="market-k">${esc(label)}</span>
        <b class="market-v">${won(value)}</b>
        ${delta ? `<span class="market-delta ${diff != null && diff > 0 ? "is-lower" : ""}">${esc(delta)}</span>` : ""}
      </div>`;
    };
    return `<div class="market-card">
      <div class="market-head">
        <h3 class="market-title">${icon("chart")}${esc(t("fee.marketTitle"))}</h3>
        <span class="src-tag src-market">${esc(t("fee.marketChannel"))}</span>
      </div>
      <div class="market-grid">
        ${cell(t("common.weekday"), wd, fees.weekday)}
        ${cell(t("common.weekendHoliday"), we, fees.weekend)}
      </div>
      <p class="market-desc">${esc(t("fee.marketDesc"))}</p>
      ${nineHoleCourse ? `<p class="market-desc">${esc(t("fee.marketNineHoleNote"))}</p>` : ""}
      ${meta ? `<p class="market-meta">${esc(meta)}</p>` : ""}
      ${url}
    </div>`;
  })();

  const s1 = `<section class="section" id="s1" aria-labelledby="s1-h">
    <div class="section-head">
      <h2 id="s1-h">${iconTile("card", "blue", "sm")}${esc(t("sec.fee"))}</h2>
      <p class="section-desc">${esc(fees.holes == null
        ? t("fee.descUnknown")
        : t("fee.desc", { holes: fees.holes }))}</p>
    </div>
    <div class="section-body">
      ${unavailable ? `<div class="callout warn"><strong>${icon("alert")}${esc(t("fee.unavailableTitle"))}</strong>${esc(t("fee.unavailableBody"))}</div>` : ""}
      ${feeCardsHTML}
      ${marketBlock}
      ${extra.costModel ? `<div id="cost-calc" class="calc-slot"></div>` : ""}
      <div id="fee-history" class="hist-slot"></div>
      ${extra.planModel ? `<div id="round-plan" class="plan-slot"></div>` : ""}
      ${asOf ? `<p class="source-line">${isAdmin() ? esc(t("fee.asOfAdmin", { basis: fee.basis || "", date: fmtDate(asOf) })) : esc(t("fee.asOf", { date: fmtDate(asOf) }))} ${staleNote}</p>` : ""}
      ${member && (member.weekday || member.weekend) ? `<div class="inline-fact">
        <span class="inline-fact-label">${esc(t("fee.memberTitle"))}</span>
        <span>${member.weekday ? `${esc(t("common.weekday"))} ${won(member.weekday)}` : ""}${member.weekday && member.weekend ? " · " : ""}${member.weekend ? `${esc(t("common.weekend"))} ${won(member.weekend)}` : ""}</span>
      </div>` : ""}
      ${detailRows.length ? `<dl class="fact-list">${detailRows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${v}</dd></div>`).join("")}</dl>` : ""}
      ${tableHTML}

      <div class="policy-grid">
        <div class="policy-card">
          <h3 class="card-title">${icon("calendar")}${esc(t("fee.openTitle"))}</h3>
          ${cancel.open_cycle
            ? `<p class="policy-text">${esc(isAdmin() ? cancel.open_cycle : publicNote(cancel.open_cycle))}</p>`
            : `<p class="policy-text muted">${esc(t("fee.openFallback"))}</p>`}
        </div>
        <div class="policy-card">
          <h3 class="card-title">${icon("clock")}${esc(t("fee.cancelTitle"))}</h3>
          ${timeline}
          ${cancelText
            ? `<p class="policy-text">${esc(cancelText)}</p>`
            : `<p class="policy-text muted">${esc(t("fee.cancelFallback"))}</p>`}
          ${visibleText(cancel.notes) ? `<p class="policy-text muted">${esc(visibleText(cancel.notes))}</p>` : ""}
          ${evidenceDetails(cancel.evidence, t("ev.cancel"))}
          ${evidenceDetails(cancel.weather_evidence, t("ev.weather"))}
        </div>
      </div>
      ${channelBlockHTML(c, extra.channels)}
      ${fee.note && visibleText(fee.note) ? `<p class="source-line">${esc(visibleText(fee.note))}</p>` : ""}
      ${isAdmin() && (fee.sources ?? []).length ? `<p class="source-line">출처: ${(fee.sources ?? []).slice(0, 4).map((s) => s.url ? `<a class="link" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.source || shortUrl(s.url))}</a>` : esc(s.source || "")).join(" · ")}</p>` : ""}
    </div>
  </section>`;

  /* 02 코스 스펙 */
  const grass = co.grass ?? {};
  const grassCards = (Object.keys(GRASS) as Array<keyof typeof GRASS>).map((k) => {
    const t = valCell(grass[k]);
    if (!t) return "";
    const dot = k === "tee" ? "is-tee" : k === "fairway" ? "is-fairway" : "is-green";
    return `<div class="grass-card">
      <span class="grass-dot ${dot}" aria-hidden="true"></span>
      <span class="grass-label">${GRASS[k]}</span>
      <span class="grass-value">${esc(t)}</span>
    </div>`;
  }).filter(Boolean).join("");

  let kgaHTML = "";
  const kga = co.kga ?? null;
  if (kga) {
    const combos = kga.hole_combinations ?? [];
    const rows: string[] = [];
    for (const cb of combos.slice(0, 4)) {
      if (typeof cb === "string") continue;
      for (const t of (cb.tees ?? []).slice(0, 8)) {
        rows.push(`<tr><td>${esc([cb.course_name_1, cb.course_name_2].filter(Boolean).join(" + "))}</td>
          <td>${esc(t.tee || "")}</td><td>${esc(t.gender || "")}</td>
          <td class="num">${fmtNum(t.length_yds)}</td><td class="num">${fmtNum(t.course_rating, 1)}</td><td class="num">${fmtNum(t.slope_rating)}</td></tr>`);
      }
    }
    if (rows.length) {
      kgaHTML = `<details class="more-box"><summary>${esc(t("course.kgaSummary", { n: rows.length }))}</summary>
        <div class="table-wrap"><table>
        <thead><tr><th scope="col">${esc(t("course.kgaCombo"))}</th><th scope="col">${esc(t("course.kgaTee"))}</th><th scope="col">${esc(t("course.kgaGender"))}</th><th scope="col">${esc(t("course.kgaLength"))}</th><th scope="col">${esc(t("course.kgaRating"))}</th><th scope="col">${esc(t("course.kgaSlope"))}</th></tr></thead>
        <tbody>${rows.join("")}</tbody></table></div>
        ${isAdmin() ? `<p class="source-line">출처: 대한골프협회(KGA) 코스레이팅™/슬로프레이팅™ · 18홀 조합 단위</p>` : ""}
      </details>`;
    }
  }

  const holes = m.holes ?? {};
  const holeText = [
    holes.total ? t("course.holesTotal", { n: holes.total }) : null,
    holes.member ? t("course.holesMember", { n: holes.member }) : null,
    holes.public ? t("course.holesPublic", { n: holes.public }) : null,
    holes.non_member ? t("course.holesNonMember", { n: holes.non_member }) : null,
  ].filter(Boolean).join(" · ");
  const yard = co.length_m ? Math.round(co.length_m * 1.0936) : null;
  const courseNames = co.course_names ? visibleText(textOf(co.course_names)) : "";
  // 데이터에 참·거짓으로 들어온 야간 운영 값은 '운영'으로 편다
  const rawNight: unknown = co.night_light;
  const nightLight = rawNight === true ? t("common.operating") : valCell(rawNight);

  const s2 = `<section class="section" id="s2" aria-labelledby="s2-h">
    <div class="section-head">
      <h2 id="s2-h">${iconTile("grass", "green", "sm")}${esc(t("sec.course"))}</h2>
      <p class="section-desc">${esc(t("course.desc"))}</p>
    </div>
    <div class="section-body">
      ${co.length_m ? `<div class="spec-hero">
        <div class="spec-hero-main">
          <span class="spec-label">${esc(t("course.lengthLabel"))}</span>
          <p class="spec-value">${fmtNum(co.length_m)}<span class="spec-unit">m</span> <small>${yard ? `${fmtNum(yard)}yd` : ""}</small></p>
        </div>
        ${gauge({
          value: co.length_m, min: 4800, max: 7800,
          ticks: [{ at: 4800, label: "4.8km" }, { at: 6300, label: "6.3km" }, { at: 7800, label: "7.8km" }],
          label: `${t("course.lengthLabel")} ${fmtNum(co.length_m)}m`,
        })}
        <p class="spec-hint">${esc(t("course.lengthHint"))}</p>
      </div>` : ""}
      <dl class="spec-facts">
        ${holeText ? `<div><dt>${esc(t("course.holeConfig"))}</dt><dd>${esc(holeText)}</dd></div>` : ""}
        ${co.par ? `<div><dt>${esc(t("course.par"))}</dt><dd>${co.par}</dd></div>` : ""}
        ${(co.blocks ?? []).length ? `<div><dt>${esc(t("course.blocks"))}</dt><dd>${esc((co.blocks ?? []).join(" · "))}</dd></div>` : ""}
        ${(m.course_blocks ?? []).length ? `<div><dt>${esc(t("course.blockNames"))}</dt><dd>${esc((m.course_blocks ?? []).join(" · "))}</dd></div>` : ""}
        ${courseNames ? `<div><dt>${esc(t("course.names"))}</dt><dd>${esc(courseNames)}</dd></div>` : ""}
        ${nightLight ? `<div><dt>${esc(t("course.night"))}</dt><dd>${esc(nightLight)}</dd></div>` : ""}
        ${c.slope?.value != null ? `<div><dt>${esc(t("course.kgaSlope"))}</dt><dd title="${esc(t("detail.slopeBadgeTitle"))}">${esc(String(c.slope.value))} <span class="muted">${esc(c.slope.tee === "median" ? "KGA" : `KGA · ${c.slope.tee}`)}</span></dd></div>` : ""}
      </dl>
      ${grassCards ? `<div class="grass-cards">${grassCards}</div>` : ""}
      ${(co.extra_courses ?? []).length ? `<div class="extra-courses"><h3 class="card-title">${esc(t("course.extra"))}</h3>${extraCoursesHTML(co.extra_courses ?? [])}</div>` : ""}
      ${kgaHTML}
      ${co.hole_by_hole ? `<details class="more-box"><summary>${esc(t("course.holeByHole"))}</summary><pre class="pre">${esc(JSON.stringify(co.hole_by_hole, null, 1))}</pre></details>` : ""}
    </div>
  </section>`;

  /* 03 위치·교통 (M2) — 주소·최단 IC·지도 앱·주차·셔틀. 확인된 값만, 없으면 '미확인' */
  const locModel: LocationModel = {
    id: c.id,
    name: c.name,
    region: [c.sido, c.sigungu].filter(Boolean).join(" "),
    addressRoad: valCell(m.address_road) ?? valCell(m.address) ?? "",
    addressLot: valCell(m.address_lot) ?? "",
    addressFlag: m.address_flag ?? "",
    addressSource: valCell(m.address_source) ?? "",
    addressCheckedAt: m.address_checked_at ?? "",
    sections: (m.membership_sections ?? []).map((s) => ({
      type: s.type,
      holes: s.holes,
      addressRoad: s.address_road ?? "",
      addressLot: s.address_lot ?? "",
      tel: s.tel ?? null,
      separate: Boolean(s.separate),
    })),
    ic: m.nearest_ic?.name
      ? { name: m.nearest_ic.name, km: m.nearest_ic.distance_km ?? null }
      : null,
    icNote: m.nearest_ic_note ? visibleText(m.nearest_ic_note) : "",
    lat: c.lat ?? m.lat ?? null,
    lng: c.lng ?? m.lng ?? null,
    parking: valCell(fac.parking?.value) ?? "",
    transit: valCell(fac.shuttle?.value) ?? "",
    tel: c.tel ?? m.tel ?? null,
  };
  const sLoc = locationSection(locModel);

  /* 04 현장 운영 */
  const opsTiles: string[] = [];
  const opsUnknown: string[] = [];
  for (const k of Object.keys(OPS) as OpsKey[]) {
    const v = ops[k];
    if (!v) { opsUnknown.push(OPS[k]); continue; }
    const t = valCell(v.value);
    if (t) {
      const tone = toneOf(t);
      const mat = k === "mat" ? matFact(t) : null;
      opsTiles.push(tile(OPS_ICON[k], OPS[k], mat ? mat.value : t, {
        tone: mat ? mat.tone : tone.tone,
        badgeText: mat ? mat.label : tone.label,
      }));
    } else opsUnknown.push(OPS[k]);
  }
  const s3 = (isAdmin() || opsTiles.length) ? `<section class="section" id="s3" aria-labelledby="s3-h">
    <div class="section-head">
      <h2 id="s3-h">${iconTile("golf", "orange", "sm")}${esc(t("sec.ops"))}</h2>
      <p class="section-desc">${esc(t("ops.desc"))}</p>
    </div>
    <div class="section-body">
      ${opsTiles.length ? `<div class="tiles">${opsTiles.join("")}</div>`
        : `<div class="callout"><strong>${icon("info")}${esc(t("ops.emptyTitle"))}</strong>${esc(t("ops.emptyBody"))}</div>`}
      ${unconfirmedBox("운영 정보", opsUnknown)}
      ${isAdmin() && ops.browser_official
        ? `<details class="more-box"><summary>수집 원문 보기</summary><pre class="pre">${esc(JSON.stringify(ops.browser_official, null, 1))}</pre></details>`
        : ""}
    </div>
  </section>` : "";

  /* 05 부대시설 */
  const facTiles: string[] = [];
  const facUnknown: string[] = [];
  for (const k of Object.keys(FAC) as FacilityKey[]) {
    const v = fac[k];
    if (!v) { facUnknown.push(FAC[k]); continue; }
    const t = valCell(v.value);
    if (t) {
      const tone = toneOf(t, k === "closed_days");
      facTiles.push(tile(FAC_ICON[k], FAC[k], t, { tone: tone.tone, badgeText: tone.label }));
    } else facUnknown.push(FAC[k]);
  }
  const s4 = (isAdmin() || facTiles.length) ? `<section class="section" id="s4" aria-labelledby="s4-h">
    <div class="section-head">
      <h2 id="s4-h">${iconTile("building", "purple", "sm")}${esc(t("sec.facility"))}</h2>
      <p class="section-desc">${esc(t("fac.desc"))}</p>
    </div>
    <div class="section-body">
      ${facTiles.length ? `<div class="tiles">${facTiles.join("")}</div>` : `<div class="callout"><strong>${icon("info")}${esc(t("fac.emptyTitle"))}</strong>${esc(t("fac.emptyBody"))}</div>`}
      ${unconfirmedBox("시설 정보", facUnknown)}
      ${isAdmin() && (fac.gf_facilities ?? []).length ? `<p class="source-line">참고(공식 시설 목록): ${esc((fac.gf_facilities ?? []).slice(0, 3).join(" / "))}</p>` : ""}
    </div>
  </section>` : "";

  /* 06 브리핑·공지 */
  const alert: BriefingAlert | null | undefined = br.alert;
  const items = br.notices?.items ?? [];
  const { real, products } = splitNotices(items);
  // 게시일이 없는 공지는 <time> 자체를 넣지 않는다 — 빈 날짜 칸 대신 제목이 왼쪽부터 시작한다
  const noticeTime = (date: string): string => date
    ? `<time datetime="${esc(date.replaceAll(".", "-"))}">${esc(date)}</time>`
    : "";
  // 공지 제목도 일반 화면에서는 출처·확인일 메타를 지운다(관리자 모드는 원문 그대로)
  const noticeTitle = (title: string): string => esc(isAdmin() ? title : publicNote(title));
  const noticeHTML = real.length
    ? `<ul class="notice-list">${real.slice(0, 10).map((n) => `<li${n.date ? "" : ' class="is-undated"'}>
        ${noticeTime(n.date)}
        <span class="notice-title">${n.url
          ? `<a class="link" href="${esc(n.url)}" target="_blank" rel="noopener noreferrer">${noticeTitle(n.title)}</a>`
          : noticeTitle(n.title)}</span>
      </li>`).join("")}</ul>`
    : `<p class="section-desc">${esc(t("notice.empty"))}</p>`;
  const period = alert ? periodText(alert.period) : "";
  const alertSummary = alert ? visibleText(alert.summary) : "";
  const alertDetail = alert ? visibleText(alert.detail) : "";
  // 공지 요약·코스 메모는 불릿 목록으로 나눠 렌더링한다(빈 값이면 카드 자체를 그리지 않는다)
  const noticeSummaryBody = br.recent_notice_text ? briefBodyHTML(visibleText(br.recent_notice_text)) : "";
  const courseNotesBody = br.course_notes ? briefBodyHTML(visibleText(br.course_notes)) : "";
  const review = br.review;
  // 평점은 5점 만점으로 통일 — 이전 10점 필드(score_10)는 남은 데이터를 위해 절반값으로 읽는다.
  const reviewScore = review
    ? typeof review.score_5 === "number"
      ? review.score_5
      : typeof review.score_10 === "number"
        ? (review.score_10 as number) / 2
        : null
    : null;
  const s5 = `<section class="section" id="s5" aria-labelledby="s5-h">
    <div class="section-head">
      <h2 id="s5-h">${iconTile("bell", "yellow", "sm")}${esc(t("sec.notice"))}</h2>
      <p class="section-desc">${esc(t("notice.desc"))}</p>
    </div>
    <div class="section-body">
      ${alert ? `<div class="callout alert-card ${(alert.level ? LEVEL[alert.level] : undefined) ?? "info"}">
        <strong>${icon(alert.level === "closure" ? "alert" : "info")}${esc(alertSummary || (alert.confirmed ? t("notice.confirmedShort") : t("common.info")))}</strong>
        ${alertDetail && alertDetail !== alertSummary ? `<div class="alert-detail">${briefBodyHTML(alertDetail)}</div>` : ""}
        ${period && !periodAlreadyIn(alert.period, `${alertSummary} ${alertDetail}`) ? `<div class="sub">${esc(t("notice.periodPrefix", { period }))}</div>` : ""}
        ${isAdmin() && alert.source_url ? `<div class="sub"><a class="link" href="${esc(alert.source_url)}" target="_blank" rel="noopener noreferrer">근거 보기</a></div>` : ""}
      </div>` : ""}
      ${review && reviewScore != null ? `<div class="review-card">
        <div class="review-head"><h3 class="card-title">${icon("star")}${esc(t("notice.review"))}</h3>${review.count ? `<span class="muted">${esc(t("notice.reviewCount", { n: fmtNum(review.count) }))}</span>` : ""}</div>
        ${ratingBar(reviewScore)}
        ${review.note && visibleText(review.note) ? `<p class="source-line">${esc(visibleText(review.note))}</p>` : ""}
        ${isAdmin() && review.source ? `<p class="source-line">출처: ${review.url ? `<a class="link" href="${esc(review.url)}" target="_blank" rel="noopener noreferrer">${esc(review.source)}</a>` : esc(review.source)}${review.collected_at ? ` · 수집 ${esc(review.collected_at)}` : ""}</p>` : ""}
      </div>` : ""}
      ${noticeSummaryBody ? `<div class="brief-block">
        <span class="inline-fact-label">${esc(t("notice.summary"))}</span>
        <div class="brief-body">${noticeSummaryBody}</div>
      </div>` : ""}
      ${courseNotesBody ? `<div class="brief-block is-note">
        <span class="inline-fact-label">${esc(t("notice.notes"))}</span>
        <div class="brief-body">${courseNotesBody}</div>
      </div>` : ""}
      <div class="notice-block">
        <h3 class="card-title">${icon("bell")}${esc(t("notice.recent"))}</h3>
        ${noticeHTML}
        ${products.length ? `<details class="more-box"><summary>${esc(t("notice.products", { n: products.length }))}</summary>
          <ul class="notice-list is-product">${products.slice(0, 10).map((n) => `<li${n.date ? "" : ' class="is-undated"'}>${noticeTime(n.date)}<span class="notice-title">${noticeTitle(n.title)}</span></li>`).join("")}</ul>
        </details>` : ""}
        ${br.collected_at ? `<p class="source-line">${isAdmin() ? `수집 ${fmtDate(br.collected_at)}` : esc(t("notice.checked", { date: fmtDate(br.collected_at) }))}</p>` : ""}
      </div>
      ${isAdmin() && (br.unconfirmed ?? []).length ? unconfirmedBox("공지", (br.unconfirmed ?? []).slice(0, 14)) : ""}
      ${isAdmin() && (br.sources ?? []).length ? `<p class="source-line">출처: ${(br.sources ?? []).slice(0, 5).map((u) => /^https?:/.test(u) ? `<a class="link" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(u))}</a>` : esc(u)).join(" · ")}</p>` : ""}
    </div>
  </section>`;

  /* 07 동일 부지 클러스터 */
  const cluster = c.cluster ? state.clusters.get(c.cluster) ?? null : null;
  const s6 = cluster && others.length ? `<section class="section" id="s6" aria-labelledby="s6-h">
    <div class="section-head">
      <h2 id="s6-h">${iconTile("pin", "teal", "sm")}${esc(t("sec.cluster"))}</h2>
      <p class="section-desc">${esc(visibleText(cluster.relationship) || visibleText(cluster.basis) || t("cluster.descDefault"))}</p>
    </div>
    <div class="section-body">
      <div class="cluster-grid">
        ${others.map((o) => {
          const item = o.item;
          const feeV = item ? (item.green_fee?.weekend ?? item.green_fee?.weekday ?? null) : null;
          const meta = [
            item?.type && !UNKNOWN_TEXT.test(item.type) ? esc(membership(item.type)) : "",
            feeV != null ? `${esc(t("detail.greenFee"))} ${won(feeV)}~` : "",
          ].filter(Boolean).join(" · ");
          return `<div class="cluster-card">
            <div class="cluster-top">
              <h3 class="cluster-name">${o.id ? `<a class="link" href="#/c/${esc(o.id)}">${esc(o.name)}</a>` : esc(o.name)}</h3>
              ${o.holes ? `<span class="stat-pill"><b>${o.holes}</b>${esc(t("card.holesUnit"))}</span>` : ""}
            </div>
            ${meta ? `<p class="cluster-meta">${meta}</p>` : ""}
            ${o.id ? `<a class="btn btn-sm" href="#/c/${esc(o.id)}">${esc(t("cluster.detail"))}${icon("arrow-right")}</a>` : ""}
          </div>`;
        }).join("")}
      </div>
    </div>
  </section>` : "";

  /* 08 클럽 렌탈 */
  const nd = rt.nearby_delivery;
  const rentalRows: Array<[string, unknown]> = [
    [t("rental.available"), rt.available], [t("rental.fullSet"), rt.full_set != null ? won(rt.full_set) : null],
    [t("rental.feeText"), rt.fee_text], [t("rental.brand"), rt.brand], [t("rental.leftHanded"), rt.left_handed],
    [t("rental.shoes"), typeof rt.shoes === "number" ? won(rt.shoes) : rt.shoes], [t("rental.nineHole"), rt.nine_hole], [t("rental.rangeFinder"), rt.range_finder],
    [t("rental.reservation"), rt.reservation],
  ];
  const rentalTiles = rentalRows.map(([label, v]) => {
    const t = valCell(v);
    return t ? `<div class="mini-fact"><span>${esc(label)}</span><b>${esc(t)}</b></div>` : "";
  }).filter(Boolean).join("");
  const providers = (nd?.providers ?? []).map((p: NearbyDeliveryProvider) => {
    const bookable = p.bookable !== false && !/중단|불가|마감/i.test(p.operating_status ?? "");
    const price = visibleText(p.price_headline);
    const basis = visibleText(p.basis);
    const meta = [basis, visibleText(p.operating_status)].filter(Boolean).join(" · ");
    return `<div class="provider${bookable ? "" : " is-off"}">
      <div class="provider-top">
        <h3 class="provider-name">${esc(p.name)}</h3>
        <span class="badge ${bookable ? "ok" : "danger"}">${esc(bookable ? t("rental.bookable") : t("rental.stopped"))}</span>
      </div>
      ${price ? `<p class="provider-price">${esc(price)}</p>` : ""}
      ${meta ? `<p class="provider-meta">${esc(meta)}</p>` : ""}
      <div class="provider-actions">
        ${p.phone ? `<a class="btn btn-sm" href="tel:${esc(String(p.phone).replace(/[^\d+]/g, ""))}">${icon("phone")}${esc(p.phone)}</a>` : ""}
        ${p.coverage ? `<span class="tag">${esc(t("rental.regionTag", { region: String(p.coverage) }))}</span>` : ""}
      </div>
    </div>`;
  }).join("");

  const s7 = `<section class="section" id="s7" aria-labelledby="s7-h">
    <div class="section-head">
      <h2 id="s7-h">${iconTile("bag", "blue", "sm")}${esc(t("sec.rental"))}</h2>
      <p class="section-desc">${esc(t("rental.desc"))}</p>
    </div>
    <div class="section-body">
      ${rentalTiles ? `<div class="mini-facts">${rentalTiles}</div>` : `<div class="callout"><strong>${icon("info")}${esc(t("rental.noSelf"))}</strong>${esc(t("rental.noSelfBody"))}</div>`}
      ${evidenceDetails(rt.evidence, t("ev.rental"))}
      ${nd && (nd.providers ?? []).length ? `<div class="providers">
        <div class="providers-head"><h3 class="card-title">${esc(t("rental.regionProviders", { region: nd.region || "", n: (nd.providers ?? []).length }))}</h3>
        <a class="link" href="#/rental">${esc(t("rental.allLink"))}</a></div>
        ${providers}
        <p class="source-line">${esc(nd.note_code || "")}${nd.verified_at ? (isAdmin() ? ` · 확인 ${esc(nd.verified_at)}` : ` · ${esc(t("common.updated"))} ${esc(fmtDate(nd.verified_at))}`) : ""}</p>
      </div>` : `<p class="section-desc"><a class="link" href="#/rental">${esc(t("rental.allLink"))}</a></p>`}
    </div>
  </section>`;

  /* 데이터 정보 */
  const covRows = COVERAGE_LABELS.map(([k, label]) => {
    const v = cov[k];
    return typeof v === "number" ? coverageBar(label(), v) : "";
  }).join("");
  const updated = updatedAt(d.meta?.normalized_at, d.meta?.generated_at);
  // M9 — 값마다 확인일이 다르므로 한 줄로 모아 보여 준다. 90일이 지난 값만 덧붙인다
  const feeAsOf = fmtDate(fee.as_of || fee.checked_at);
  const noticeAsOf = fmtDate(br.collected_at);
  const staleParts: string[] = [];
  for (const [label, iso] of [[t("data.summaryFeeTag"), fee.as_of || fee.checked_at], [t("data.summaryNoticeTag"), br.collected_at]] as Array<[string, string | null | undefined]>) {
    const age = daysSince(iso);
    if (age != null && age > 90) staleParts.push(t("data.staleDays", { label, n: age }));
  }
  const dataSummary = `<p class="data-summary">${esc(t("data.summaryPrefix"))} ${[
    feeAsOf ? t("data.summaryFee", { date: feeAsOf }) : "",
    noticeAsOf ? t("data.summaryNotice", { date: noticeAsOf }) : "",
    updated ? t("data.summaryCollected", { date: updated }) : "",
  ].filter(Boolean).join(" · ")}${staleParts.length ? ` — <span class="stale-inline">${esc(t("data.staleWarn", { parts: staleParts.join(" · ") }))}</span>` : ""}</p>`;
  const shareUrl = `https://coursebrief.pages.dev/c/${c.id}/`;
  // 공유는 해시 URL 이 아니라 프리렌더 경로로 — SNS·메신저 크롤러가 구장별 OG 를 읽는 유일한 주소다
  const dataActions = `<p class="data-actions">
    <button type="button" class="link-btn" data-copy="${esc(shareUrl)}" data-copy-label="${esc(t("data.share"))}">${icon("copy")}${esc(t("data.share"))}</button>
    <span class="dot" aria-hidden="true">·</span>
    <button type="button" class="link-btn" data-embed="${esc(c.id)}">${icon("external")}${esc(t("embed.copy"))}</button>
    <span class="dot" aria-hidden="true">·</span>
    <a class="link" href="#/report?c=${esc(c.id)}">${esc(t("data.report"))}</a>
  </p>`;
  const dataInfo = isAdmin()
    ? `<section class="section" id="s8" aria-labelledby="s8-h">
        <div class="section-head"><h2 id="s8-h">${iconTile("chart", "grey", "sm")}${esc(t("sec.dataAdmin"))}</h2>
        <p class="section-desc">7개 영역 채움률이에요. 비어 있는 값은 '미확인'이고 '없음'과 달라요.</p></div>
        <div class="section-body"><div class="cov-list">${covRows}</div>
        ${dataSummary}
        <p class="source-line">수집 ${esc(updated)} · 스키마 ${esc(d.meta?.schema || "")} · <a class="link" href="${REPO_URL}/blob/main/data/v29/schema.md" target="_blank" rel="noopener noreferrer">스키마 문서</a> · <a class="link" href="#/admin-qa">QA 대시보드</a> · <a class="link" href="${REPO_URL}/blob/main/docs/API.md" target="_blank" rel="noopener noreferrer">API 문서</a></p>
        ${dataActions}</div>
      </section>`
    : `<section class="section" id="s8" aria-labelledby="s8-h">
        <div class="section-head"><h2 id="s8-h">${iconTile("chart", "grey", "sm")}${esc(t("sec.data"))}</h2>
        <p class="section-desc">${esc(t("data.basisDesc", { date: updated || "—" }))}</p></div>
        <div class="section-body">${dataSummary}${dataActions}</div>
      </section>`;

  return {
    html: `${s1}${s2}${sLoc}${s3}${s4}${s5}${s6}${s7}${dataInfo}`,
    visible: { s3: Boolean(s3), s4: Boolean(s4), s6: Boolean(s6) },
  };
}

function unconfirmedBox(label: string, labels: string[]): string {
  // 미확인 목록은 수집·검증용 정보이므로 관리자 모드에서만 DOM 에 넣는다
  if (!isAdmin() || !labels.length) return "";
  return `<details class="more-box unconfirmed"><summary>확인하지 못한 ${label} ${labels.length}개</summary>
    <p>${esc(labels.join(" · "))}</p>
    <p class="muted">값이 없다는 건 '없음'이 아니라 '확인하지 못함'이에요. 전화로 확인해 주세요.</p>
  </details>`;
}

function extraCoursesHTML(list: Array<ExtraCourse | string>): string {
  return `<div class="extra-courses-list">${list.map((raw) => {
    const x: ExtraCourse = typeof raw === "string" ? { name: raw } : raw;
    const title = [visibleText(x.name) || t("course.extraName"), x.holes ? t("filter.holesValue", { n: x.holes }) : "", visibleText(x.type)].filter(Boolean).join(" · ");
    const facts = [
      x.open_hours ? t("course.extraOpen", { v: visibleText(x.open_hours) }) : "",
      x.closed ? t("course.extraClosed", { v: visibleText(x.closed) }) : "",
      x.tel ? t("course.extraTel", { v: visibleText(x.tel) }) : "",
      x.fee ? t("course.extraFee", { v: visibleText(x.fee) }) : "",
    ].map((s) => s.trim()).filter(Boolean).join(" · ");
    return `<div class="extra-course">
      <strong>${esc(title)}</strong>
      ${facts ? `<div class="sub">${esc(facts)}</div>` : ""}
      ${visibleText(x.note) ? `<div class="sub">${esc(visibleText(x.note))}</div>` : ""}
    </div>`;
  }).join("")}</div>`;
}

/* ---------------- 비교 화면 ---------------- */

function clip(text: string, max: number): string {
  return text.length > max ? `${text.slice(0, Math.max(0, max - 1))}…` : text;
}

/** 비교표 한 열 — 값이 없는 항목은 빈 문자열로 두고 화면이 '미확인'으로 적는다 */
function compareColumn(c: CourseIndexItem, d: CourseDetail | null): CompareColumn {
  const fees = feeView(d?.fee, c);
  const ops = d?.ops ?? {};
  const fac = d?.facilities ?? {};
  // 비교표는 가격을 나란히 놓는 화면이라, 공식 정가가 없으면 관측 최저가를 쓰고 '(관측 최저)'로 구분한다
  const bestWeekend = withMarket(fees.weekend, fees.marketWeekend);
  const bestWeekday = withMarket(fees.weekday, fees.marketWeekday);
  const val = (x: unknown): string => visibleText(textOf(x));
  const green = bestWeekend.value ?? bestWeekday.value;
  // 기준 홀수가 18홀이 아니면 금액 옆에 밝힌다 — 9홀 요금을 18홀과 나란히 놓고 비교하지 않도록
  const holesTag = fees.holes === 18
    ? ""
    : ` (${fees.holes == null ? t("cost.holesUnknown") : t("compare.holesBasis", { n: fees.holes })})`;
  let total4 = "";
  if (green != null) {
    // 계산기·목록 총액 정렬과 같은 함수(teamTotal)로 합산한다 — 카트비 단위(1인당·팀당·포함)
    const tt = teamTotal({
      greenPerPerson: green,
      players: 4,
      cart: fees.cart,
      cartUnit: fees.cartUnit,
      caddie: fees.caddie,
      caddieNone: fees.caddieNone,
    });
    const missing: string[] = [];
    if (tt.cartMissing) missing.push(t("compare.row.cart"));
    if (tt.cartUnitUnknown) missing.push(`${t("compare.row.cart")} ${t("common.unitUnknown")}`);
    if (tt.caddieMissing) missing.push(t("compare.row.caddie"));
    total4 = `${won(tt.total ?? 0)}${missing.length ? ` (${t("compare.excluded", { labels: missing.join("·") })})` : ""}`;
  }
  const cancelPolicy = d?.cancel?.cancel_policy;
  const cancelText = visibleText(typeof cancelPolicy === "string" ? cancelPolicy : cancelPolicy ? textOf(cancelPolicy) : "");
  const place = [c.sido, c.sigungu].filter(Boolean).join(" ");
  const ic = d?.master?.nearest_ic?.name ? ` · ${d.master.nearest_ic.name}` : "";

  return {
    id: c.id,
    name: c.name,
    sub: `${place}${c.holes ? ` · ${t("filter.holesValue", { n: c.holes })}` : ""}`,
    values: {
      weekend: bestWeekend.value != null
        ? `${won(bestWeekend.value)}${bestWeekend.source === "market" ? ` (${t("common.market")})` : ""}${holesTag}`
        : "",
      weekday: bestWeekday.value != null
        ? `${won(bestWeekday.value)}${bestWeekday.source === "market" ? ` (${t("common.market")})` : ""}${holesTag}`
        : "",
      total4,
      cart: fees.cartUnit === "included"
        ? t("common.includedGreen")
        : fees.cart != null
          ? `${won(fees.cart)} / ${cartUnitTag(fees.cartUnit)}`
          : "",
      caddie: fees.caddieNone ? t("fee.noCaddie") : fees.caddie != null ? `${won(fees.caddie)} / ${t("common.perTeam")}` : "",
      players2: val(ops.two_player?.value),
      players3: val(ops.three_player?.value),
      players5: val(ops.five_player?.value),
      nocaddie: val(ops.nocaddie?.value),
      night: val(fac.night?.value),
      lodging: val(fac.lodging?.value),
      cancel: cancelText ? clip(cancelText, 120) : "",
      open: d?.cancel?.open_cycle ? clip(visibleText(d.cancel.open_cycle), 80) : "",
      holes: [c.holes ? t("filter.holesValue", { n: c.holes }) : "", c.type && !UNKNOWN_TEXT.test(c.type) ? membership(c.type) : ""].filter(Boolean).join(" · "),
      rating: c.rating != null ? `${c.rating.toFixed(1)} / 5${c.reviews ? ` (${c.reviews})` : ""}` : "",
      slope: c.slope?.value != null ? (c.slope.tee === "median" ? `${c.slope.value}` : `${c.slope.value} (${c.slope.tee})`) : "",
      place: `${place}${ic}`,
      rental: val(d?.rental?.available),
      phone: c.tel ?? "",
    },
  };
}

async function renderCompare(idsParam: string): Promise<void> {
  const index = getIndex();
  const view = $<HTMLElement>("#view-page");
  const wanted = idsParam.split(",").map((s) => decodeURIComponent(s.trim())).filter(Boolean);
  const items: CourseIndexItem[] = [];
  for (const id of wanted) {
    const item = index.courses.find((c) => c.id === id);
    if (item && !items.some((x) => x.id === id)) items.push(item);
    if (items.length >= 4) break;
  }

  if (!items.length) {
    view.innerHTML = comparePageHTML([]);
    wireComparePage(view);
    updateCompareBar();
    setTitle(t("title.compare"));
    return;
  }

  view.innerHTML = `<div class="page"><p class="section-desc" role="status">${esc(t("page.compareLoading"))}</p></div>`;
  const details = await Promise.all(items.map(async (item) => {
    if (!item.detail) return null;
    try {
      return await loadJSON<CourseDetail>(`courses/${item.id}.json`, index.dataset.built_at);
    } catch (err) {
      console.warn(err);
      return null;
    }
  }));

  view.innerHTML = comparePageHTML(items.map((item, i) => compareColumn(item, details[i] ?? null)));
  wireComparePage(view);
  updateCompareBar();
  setTitle(t("title.compare"));
  window.scrollTo({ top: 0 });
}

/* ---------------- 렌탈 페이지 ---------------- */

function dayPrice(text?: string | null): number | null {
  if (!text) return null;
  // "1박2일 50,000원", "+1일 10,000원" 같은 조건부·추가 요금은 1일 기준가가 아니다
  const re = /(?:^|[^0-9박+])(?:1일|일)\s*([0-9][0-9,]{2,})\s*원/g;
  let m: RegExpExecArray | null;
  let best: number | null = null;
  while ((m = re.exec(text)) !== null) {
    const v = Number(m[1].replace(/,/g, ""));
    if (!Number.isFinite(v)) continue;
    if (best === null || v < best) best = v;
  }
  return best;
}

function isBookable(p: RentalProvider): boolean {
  // 업체가 명시한 예약 가능 여부가 있으면 그 값을 먼저 믿는다(문구 해석보다 정확하다)
  if (p.bookable === false) return false;
  return !/중단|불가|마감|sold\s*out/i.test(p.status ?? "");
}

let rentalRegion = "";

function renderRental(): void {
  const r = state.rental;
  if (!r) {
    $<HTMLElement>("#view-page").innerHTML = `<div class="page">
      <h1 class="page-title" tabindex="-1">${esc(t("rental.pageTitle"))}</h1>
      <div class="state-box" role="alert"><span class="state-icon">${icon("alert")}</span>
      <h2 class="state-title">${esc(t("rental.failTitle"))}</h2>
      <p class="state-desc">${esc(t("rental.failDesc"))}</p>
      <button class="btn" type="button" id="rental-retry">${esc(t("detail.retry"))}</button></div></div>`;
    $<HTMLButtonElement>("#rental-retry")?.addEventListener("click", () => void renderRental());
    setTitle(t("title.rental"));
    return;
  }
  const all = r.providers ?? [];
  const regions: RentalRegion[] = ["수도권", "강원", "충청", "호남", "영남", "제주"];
  const region = rentalRegion as RentalRegion | "";
  const filtered = region ? all.filter((p) => (p.regions ?? []).includes(region)) : all;
  const sorted = [...filtered].sort((a, b) => {
    const ba = isBookable(a) ? 0 : 1;
    const bb = isBookable(b) ? 0 : 1;
    if (ba !== bb) return ba - bb;
    const pa = dayPrice(a.price) ?? Infinity;
    const pb = dayPrice(b.price) ?? Infinity;
    if (pa !== pb) return pa - pb;
    return a.name.localeCompare(b.name, "ko");
  });
  const soldOut = all.filter((p) => !isBookable(p)).length;

  const cards = sorted.map((p) => {
    const bookable = isBookable(p);
    const day = dayPrice(p.price);
    const langs = (p.languages ?? "").split(/[·,]/).map((s) => s.trim()).filter(Boolean);
    return `<article class="rental-card${bookable ? "" : " is-off"}">
      <div class="rental-head">
        <div>
          <h2 class="rental-name">${esc(p.name)}</h2>
          <p class="rental-regions">${(p.regions ?? []).map((rg) => `<span class="tag">${esc(rg)}</span>`).join("")}</p>
        </div>
        <span class="badge ${bookable ? "ok" : "danger"}">${esc(bookable ? t("rental.bookable") : t("rental.stopped"))}</span>
      </div>
      <div class="rental-price">
        ${day != null
          ? `<span class="rental-price-k">${esc(t("rental.dayBasis"))}</span><span class="rental-price-v">${won(day)}</span>`
          : visibleText(p.price_headline ?? p.price)
            ? `<span class="rental-price-k">${esc(t("rental.priceLabel"))}</span><span class="rental-price-v is-text">${esc(visibleText(p.price_headline ?? p.price))}</span>`
            : ""}
      </div>
      ${day != null && p.price ? `<p class="rental-price-raw">${esc(p.price)}</p>` : ""}
      ${day == null && visibleText(p.price_detail ?? p.price) && visibleText(p.price_headline)
        ? `<p class="rental-price-raw">${esc(visibleText(p.price_detail ?? p.price))}</p>` : ""}
      <dl class="rental-facts">
        ${p.brands ? `<div><dt>${esc(t("rental.club"))}</dt><dd>${esc(p.brands)}</dd></div>` : ""}
        ${p.delivery ? `<div><dt>${esc(t("rental.deliveryTitle"))}</dt><dd>${esc(p.delivery)}</dd></div>` : ""}
        ${p.status ? `<div><dt>${esc(t("rental.statusTitle"))}</dt><dd>${esc(p.status)}</dd></div>` : ""}
        ${langs.length ? `<div><dt>${esc(t("rental.languages"))}</dt><dd>${langs.map((l) => `<span class="tag">${esc(l)}</span>`).join(" ")}</dd></div>` : ""}
        ${p.course_count ? `<div><dt>${esc(t("rental.courseCount"))}</dt><dd>${esc(t("rental.countPlaces", { n: p.course_count }))}</dd></div>` : ""}
      </dl>
      ${p.caution ? `<p class="provider-caution">${esc(p.caution)}</p>` : ""}
      <div class="rental-actions">
        ${p.phone ? `<a class="btn btn-sm" href="tel:${esc(String(p.phone).replace(/[^\d+]/g, ""))}">${icon("phone")}${esc(p.phone)}</a>` : ""}
        ${p.url ? `<a class="btn btn-ghost btn-sm" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer">${icon("external")}${esc(t("detail.homepage"))}</a>` : ""}
      </div>
    </article>`;
  }).join("");

  const verified = r.dataset?.verified_at ?? "";
  const metaTail = t("rental.meta", { regions: regions.length, n: all.length });
  const meta = isAdmin()
    ? `조사 ${esc(verified)} · ${metaTail} · <a class="link" href="${REPO_URL}/blob/main/data/v29/rental_deliveries.md" target="_blank" rel="noopener noreferrer">원문 조사 노트</a>`
    : `${verified ? t("rental.metaUpdated", { date: fmtDate(verified), tail: metaTail }) : metaTail}`;

  $<HTMLElement>("#view-page").innerHTML = `<div class="page">
    <header class="page-head">
      ${iconTile("bag", "blue", "lg")}
      <div class="page-head-text">
        <h1 class="page-title" tabindex="-1">${esc(t("rental.pageTitle"))}</h1>
        <p class="page-lead">${esc(t("rental.lead"))}</p>
      </div>
    </header>
    <div class="stat-row">
      <div class="stat"><span class="stat-n">${all.length}</span><span class="stat-l">${esc(t("rental.statProviders"))}</span></div>
      <div class="stat"><span class="stat-n">${all.length - soldOut}</span><span class="stat-l">${esc(t("rental.bookable"))}</span></div>
      <div class="stat"><span class="stat-n">${soldOut}</span><span class="stat-l">${esc(t("rental.stopped"))}</span></div>
      <div class="stat"><span class="stat-n">${regions.length}</span><span class="stat-l">${esc(t("rental.statRegions"))}</span></div>
    </div>
    ${r.summary ? `<div class="callout"><strong>${icon("info")}${esc(t("rental.marketTitle"))}</strong>${esc(r.summary)}</div>` : ""}
    <div class="rental-filter" role="group" aria-label="${esc(t("rental.filterAria"))}">
      <button type="button" class="chip${rentalRegion === "" ? " is-on" : ""}" data-region="" aria-pressed="${rentalRegion === ""}">${esc(t("common.all"))}</button>
      ${regions.map((rg) => {
        const n = all.filter((p) => (p.regions ?? []).includes(rg)).length;
        return `<button type="button" class="chip${rentalRegion === rg ? " is-on" : ""}" data-region="${rg}" aria-pressed="${rentalRegion === rg}">${rg}<span class="chip-n">${n}</span></button>`;
      }).join("")}
    </div>
    <div class="rental-list">${cards || `<div class="state-box"><h2 class="state-title">${esc(t("rental.emptyTitle"))}</h2><p class="state-desc">${esc(t("rental.emptyBody"))}</p></div>`}</div>
    <div class="callout"><strong>${icon("info")}${esc(t("rental.gapsTitle"))}</strong>${esc(t("rental.gapsBody"))}</div>
    <p class="source-line">${meta}</p>
  </div>`;

  for (const btn of document.querySelectorAll<HTMLButtonElement>("[data-region]")) {
    btn.addEventListener("click", () => {
      rentalRegion = btn.dataset.region ?? "";
      renderRental();
    });
  }
  setTitle(t("title.rental"));
  window.scrollTo({ top: 0 });
}

/* ---------------- 데이터 소개 ---------------- */

function renderAbout(): void {
  const index = getIndex();
  const d = index.dataset;
  const c = d.counts;
  const updated = fmtDate(d.built_at);
  const cov = d.coverage ?? {};
  const covRows = COVERAGE_LABELS.map(([k, label, detail]) => {
    const v = cov[k];
    return typeof v === "number" ? coverageBar(label(), v, detail()) : "";
  }).join("");

  const lead = isAdmin()
    ? "CourseBrief는 골프장 공식 홈페이지·공지·요금표를 직접 수집하고 공개 데이터와 대조해 7개 영역으로 정리해요. 모든 값에는 출처와 확인 시점이 붙어요."
    : t("about.lead");

  const principles: Array<[string, string]> = [
    [t("about.p1t"), t("about.p1b")],
    [t("about.p2t"), t("about.p2b")],
    [t("about.p3t"), t("about.p3b")],
    [t("about.p4t"), t("about.p4b")],
  ];

  $<HTMLElement>("#view-page").innerHTML = `<div class="page">
    <header class="page-head">
      ${iconTile("chart", "grey", "lg")}
      <div class="page-head-text">
        <h1 class="page-title" tabindex="-1">${esc(t("nav.about"))}</h1>
        <p class="page-lead">${esc(lead)}</p>
      </div>
    </header>

    <div class="stat-row">
      <div class="stat"><span class="stat-n">${c.total}</span><span class="stat-l">${esc(t("about.statTotal"))}</span></div>
      <div class="stat"><span class="stat-n">${c.with_detail}</span><span class="stat-l">${esc(t("about.statDetail"))}</span></div>
      <div class="stat"><span class="stat-n">${c.operating}</span><span class="stat-l">${esc(t("status.operating"))}</span></div>
      <div class="stat"><span class="stat-n">${c.under_construction + c.planned}</span><span class="stat-l">${esc(t("about.statBuilding"))}</span></div>
      <div class="stat"><span class="stat-n">${c.suspended + c.closed}</span><span class="stat-l">${esc(t("about.statClosedShort"))}</span></div>
      <div class="stat"><span class="stat-n">${c.cancelled}</span><span class="stat-l">${esc(t("status.cancelled"))}</span></div>
    </div>

    ${isAdmin() ? `<section class="about-block">
      <h2 class="h2">${esc(t("about.coverageTitle"))}</h2>
      <p class="section-desc">${esc(t("about.coverageDesc"))}</p>
      <div class="cov-list">${covRows || `<p class="section-desc">${esc(t("about.coverageFail"))}</p>`}</div>
    </section>` : ""}

    <section class="about-block">
      <h2 class="h2">${esc(t("about.areas"))}</h2>
      <div class="area-grid">
        ${COVERAGE_LABELS.map(([k, label, detail], i) => {
          const v = cov[k];
          return `<div class="area-card">
            <span class="area-num">${String(i + 1).padStart(2, "0")}</span>
            <div class="area-body"><h3 class="area-title">${esc(label())}</h3><p class="area-desc">${esc(detail())}</p></div>
            ${isAdmin() && typeof v === "number" ? `<span class="area-cov">${Math.round(v * 100)}%</span>` : ""}
          </div>`;
        }).join("")}
      </div>
    </section>

    <section class="about-block">
      <h2 class="h2">${esc(t("about.principles"))}</h2>
      <div class="principle-grid">
        ${principles.map(([head, body]) => `<div class="principle"><h3>${esc(head)}</h3><p>${esc(body)}</p></div>`).join("")}
      </div>
    </section>

    <section class="about-block">
      <h2 class="h2">${esc(t("about.warn"))}</h2>
      <div class="callout warn">
        <strong>${icon("alert")}${esc(t("about.warnTitle"))}</strong>
        ${esc(t("about.warnBody"))}
      </div>
    </section>

    <p class="source-line">${isAdmin()
      ? `${esc(d.version)} · ${esc(updated)} 기준 · <a class="link" href="${REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 저장소</a> · <a class="link" href="${REPO_URL}/blob/main/data/v29/schema.md" target="_blank" rel="noopener noreferrer">스키마 문서</a>`
      : esc(t("foot.updated", { date: updated }))}</p>
  </div>`;
  setTitle(t("title.about"));
  window.scrollTo({ top: 0 });
}

/* ---------------- 관심 골프장(M4) ---------------- */

let bookingRules: BookingRulesFile | null = null;
let bookingRulesTried = false;

async function loadBookingRules(): Promise<BookingRulesFile | null> {
  if (bookingRules) return bookingRules;
  if (bookingRulesTried) return null;
  bookingRulesTried = true;
  try {
    const res = await fetch(`${CONFIG.dataBase}booking_rules.json`, { cache: "no-cache" });
    if (!res.ok) return null;
    bookingRules = (await res.json()) as BookingRulesFile;
    return bookingRules;
  } catch {
    return null;
  }
}

function nextSaturday(): Date {
  const base = today();
  const diff = (6 - base.getDay() + 7) % 7;
  return new Date(base.getFullYear(), base.getMonth(), base.getDate() + (diff === 0 ? 7 : diff), 12);
}

function savedRow(item: CourseIndexItem, rules: BookingRulesFile | null): string {
  const rule = rules?.rules[item.id]?.open ?? null;
  const round = nextSaturday();
  const info = rule ? openInfo(rule, round, dayTypeOf(round)) : null;
  const od = info ? daysBetween(today(), info.date) : 0;
  // 목록 화면과 완전히 같은 카드를 쓴다 — 예약 오픈 줄만 한 줄 더 붙인다
  const openLine = info
    ? t("saved.openLine", {
      date: fmtDay(info.date),
      time: info.time ? ` ${info.time}` : "",
      dday: od === 0 ? t("common.today") : od > 0 ? `D-${od}` : t("saved.openedDays", { n: -od }),
    })
    : t("saved.openUnknown");
  return cardHTML(soloGroup(item), { openLine });
}

/** 인덱스 항목 하나를 목록 카드가 쓰는 그룹 모양으로 감싼다(카드 모양을 그대로 재사용) */
function soloGroup(item: CourseIndexItem): CourseGroup {
  const fee = cheapestFee([item]);
  const total = totalFour(item);
  return {
    key: item.id,
    name: item.name,
    cluster: null,
    members: [item],
    holes: item.holes ?? 0,
    fee: fee?.value ?? null,
    total: total ?? null,
    slope: typeof item.slope?.value === "number" ? item.slope.value : null,
    rating: typeof item.rating === "number" ? item.rating : null,
    feeKind: fee?.kind ?? null,
    feeMarket: fee?.market === true,
    sido: item.sido,
    sigungu: item.sigungu ?? "",
    statuses: [item.status],
  };
}

async function renderSaved(): Promise<void> {
  const index = getIndex();
  const view = $<HTMLElement>("#view-page");
  view.innerHTML = `<div class="page"><p class="section-desc" role="status">${esc(t("page.savedLoading"))}</p></div>`;
  const rules = await loadBookingRules();
  const byId = new Map(index.courses.map((c) => [c.id, c]));
  const favs = favoriteIds().map((id) => byId.get(id)).filter((c): c is CourseIndexItem => Boolean(c));
  const recents = recentIds().map((id) => byId.get(id)).filter((c): c is CourseIndexItem => Boolean(c)).slice(0, 20);
  if (!favs.length && !recents.length) {
    view.innerHTML = `<div class="page">
      <header class="page-head">${iconTile("star", "yellow", "lg")}
        <div class="page-head-text"><h1 class="page-title" tabindex="-1">${esc(t("nav.saved"))}</h1>
        <p class="page-lead">${esc(t("saved.lead"))}</p></div></header>
      <div class="state-box"><h2 class="state-title">${esc(t("saved.emptyTitle"))}</h2>
      <p class="state-desc">${t("saved.emptyBody")}</p>
      <a class="btn" href="#/">${esc(t("compare.emptyAction"))}</a></div></div>`;
    setTitle(t("title.saved"));
    window.scrollTo({ top: 0 });
    return;
  }
  const favHTML = favs.length
    ? `<section class="saved-section"><h2 class="saved-h">${esc(t("saved.sectionSaved"))}<span>${favs.length}</span></h2><div class="saved-grid">${favs.map((c) => savedRow(c, rules)).join("")}</div></section>`
    : `<div class="callout">${esc(t("saved.emptyCallout"))}</div>`;
  const recentHTML = recents.length
    ? `<section class="saved-section"><h2 class="saved-h">${esc(t("saved.sectionRecent"))}<span>${recents.length}</span></h2>
        <div class="saved-list is-recent">${recents.map((c) => `<a class="recent-row" href="#/c/${esc(c.id)}">
          <span class="recent-name">${esc(c.name)}</span>
          <span class="recent-meta">${esc([c.sido, c.sigungu].filter(Boolean).join(" "))}${c.holes ? ` · ${esc(t("filter.holesValue", { n: c.holes }))}` : ""}</span>
          <span class="recent-fee">${c.green_fee?.weekend != null ? won(c.green_fee.weekend) : c.green_fee?.weekday != null ? won(c.green_fee.weekday) : ""}</span>
        </a>`).join("")}</div></section>`
    : "";
  view.innerHTML = `<div class="page saved-page">
    <header class="page-head">${iconTile("star", "yellow", "lg")}
      <div class="page-head-text"><h1 class="page-title" tabindex="-1">${esc(t("nav.saved"))}</h1>
      <p class="page-lead">${esc(t("saved.lead2"))}</p></div>
    </header>
    ${favHTML}
    ${recentHTML}
    <div class="saved-tools">
      <button type="button" class="btn btn-ghost btn-sm" id="saved-export">${icon("copy")}${esc(t("saved.export"))}</button>
      <button type="button" class="btn btn-ghost btn-sm" id="saved-clear">${icon("close")}${esc(t("saved.clear"))}</button>
      <span class="saved-status" role="status"></span>
    </div>
    <p class="source-line">${esc(t("saved.notesLine"))}</p>
  </div>`;
  syncFavToggles(view);
  const status = (text: string): void => {
    const node = view.querySelector<HTMLElement>(".saved-status");
    if (node) node.textContent = text;
  };
  view.querySelector("#saved-export")?.addEventListener("click", () => {
    void copyText(exportSaved()).then((ok) => status(ok ? t("saved.exported") : t("data.shareFailed")));
  });
  view.querySelector("#saved-clear")?.addEventListener("click", () => {
    if (!window.confirm(t("saved.clearConfirm"))) return;
    clearSavedAll();
    void renderSaved();
  });
  setTitle(t("title.saved"));
  window.scrollTo({ top: 0 });
}

/* ---------------- 라운드 준비 카드(M5) ---------------- */

async function renderPrepPage(id: string, dateParam: string | null): Promise<void> {
  const index = getIndex();
  const view = $<HTMLElement>("#view-page");
  const rawCourse = index.courses.find((c) => c.id === id);
  if (!rawCourse) {
    view.innerHTML = `<div class="page"><div class="state-box" role="alert"><h1 class="state-title">${esc(t("detail.notFoundTitle"))}</h1>
      <p class="state-desc">${esc(t("detail.notFoundDesc"))}</p><a class="btn" href="#/">${esc(t("detail.toList"))}</a></div></div>`;
    setTitle(t("title.notFound"));
    return;
  }
  const course = localized(rawCourse, getLang());
  view.innerHTML = `<div class="page"><p class="section-desc" role="status">${esc(t("page.prepLoading"))}</p></div>`;
  let detail: CourseDetail | null = null;
  if (course.detail) {
    try {
      detail = localized(await loadJSON<CourseDetail>(`courses/${id}.json`, index.dataset.built_at), getLang());
    } catch (e) {
      console.warn(e);
    }
  }
  const fees = feeView(detail?.fee, course);
  const ops = detail?.ops ?? {};
  const fac = detail?.facilities ?? {};
  const rt = detail?.rental ?? {};
  const opFacts: PrepFact[] = [];
  for (const k of Object.keys(OPS) as OpsKey[]) {
    const t = valCell(ops[k]?.value);
    if (!t) continue;
    if (k === "mat") {
      const m = matFact(t);
      opFacts.push({ label: OPS[k], value: m.value, badge: { label: m.label, tone: m.tone } });
    } else opFacts.push({ label: OPS[k], value: t });
  }
  const facFacts: PrepFact[] = [];
  for (const k of Object.keys(FAC) as FacilityKey[]) {
    const t = valCell(fac[k]?.value);
    if (t) facFacts.push({ label: FAC[k], value: t });
  }
  const rentalBits = [
    valCell(rt.available),
    rt.full_set != null ? won(rt.full_set) : "",
    visibleText(rt.fee_text),
  ].filter((x): x is string => Boolean(x));
  const cp = detail?.cancel?.cancel_policy;
  const model: PrepModel = {
    id: course.id,
    name: course.name,
    region: [course.sido, course.sigungu].filter(Boolean).join(" "),
    address: detail?.master?.address_road ?? detail?.master?.address ?? "",
    ic: detail?.master?.nearest_ic?.name
      ? `${detail.master.nearest_ic.name}${detail.master.nearest_ic.distance_km ? ` ${detail.master.nearest_ic.distance_km}km` : ""}`
      : "",
    tel: course.tel ?? "",
    homepage: course.homepage ?? "",
    lat: course.lat ?? detail?.master?.lat ?? null,
    lng: course.lng ?? detail?.master?.lng ?? null,
    weekdayFee: fees.weekday.value,
    weekendFee: fees.weekend.value,
    feeHoles: fees.holes,
    cart: fees.cart,
    cartUnit: fees.cartUnit,
    caddie: fees.caddie,
    caddieNone: fees.caddieNone,
    asOf: fmtDate(detail?.fee?.as_of ?? detail?.fee?.checked_at),
    cancel: (detail?.cancel?.parsed_cancel ?? null) as ParsedCancel | null,
    cancelRaw: visibleText(typeof cp === "string" ? cp : cp ? textOf(cp) : ""),
    weatherSummary: (detail?.cancel?.weather_summary ?? []).slice(0, 2),
    ops: opFacts,
    facilities: facFacts,
    rental: rentalBits.join(" · "),
    note: [visibleText(detail?.fee?.note), visibleText(detail?.cancel?.notes)].filter(Boolean).join(" "),
    updated: courseUpdatedAt(detail),
  };
  renderPrep(view, model, dateParam ?? undefined);
  setTitle(t("title.prep", { name: course.name }));
  window.scrollTo({ top: 0 });
}



/* ---------------- L4 — 공개 API·임베드 ---------------- */

/**
 * 임베드 주소.
 *  - iframe 이 실제로 거는 주소는 **정적 문서** `/embed/{id}/` 다. 루트(index.html)는
 *    `_headers` 의 X-Frame-Options: SAMEORIGIN 을 받으므로 남의 사이트에 끼울 수 없다.
 *    `/embed/*` 만 프레임 허용으로 열어 두었다(build-site.mjs).
 *  - 해시 라우트 `#/embed/{id}` 는 같은 카드를 앱 안에서 미리보기하는 용도다.
 */
function embedSrc(id: string): string {
  return `https://coursebrief.pages.dev/embed/${encodeURIComponent(id)}/`;
}

function embedSnippet(id: string): string {
  return `<iframe src="${embedSrc(id)}" title="CourseBrief" width="360" height="220" style="border:0;max-width:100%;border-radius:16px" loading="lazy"></iframe>`;
}

function openEmbedDialog(id: string): void {
  const dialog = document.querySelector<HTMLDialogElement>("#embed-dialog");
  const code = embedSnippet(id);
  if (!dialog) {
    void copyText(code);
    return;
  }
  const pre = document.querySelector<HTMLElement>("#embed-code");
  if (pre) pre.textContent = code;
  const preview = document.querySelector<HTMLElement>("#embed-preview");
  if (preview) {
    // 미리보기는 같은 출처의 상대 경로를 쓴다 — 복사되는 코드는 운영 주소(절대 URL)지만,
    // 미리보기까지 운영 서버를 부르면 로컬·스테이징에서 빈 칸이 되고 배포 전에는 프레임이 막힌다.
    preview.innerHTML = `<iframe src="/embed/${encodeURIComponent(id)}/" title="CourseBrief" width="100%" height="220" style="border:0" loading="lazy"></iframe>`;
  }
  const copyBtn = document.querySelector<HTMLButtonElement>("#embed-copy");
  if (copyBtn) {
    copyBtn.dataset.copy = code;
    copyBtn.dataset.copyLabel = t("embed.title");
  }
  openModal(dialog);
}

function wireEmbedDialog(): void {
  const dialog = document.querySelector<HTMLDialogElement>("#embed-dialog");
  if (!dialog) return;
  document.querySelector("#embed-close")?.addEventListener("click", () => {
    if (dialog.open) dialog.close();
    else dialog.removeAttribute("open");
  });
  dialog.addEventListener("click", (ev) => {
    // 바깥을 누르면 닫는다(모달 안쪽 클릭은 무시)
    if (ev.target === dialog) dialog.close();
  });
}

/** `#/embed/{id}` — 앱 틀을 벗고 카드만 보이는 경량 화면 */
function renderEmbed(id: string): void {
  const view = $<HTMLElement>("#view-page");
  const item = getIndex().courses.find((c) => c.id === id);
  if (!item) {
    view.innerHTML = `<div class="page"><p class="section-desc">${esc(t("detail.notFoundTitle"))}</p></div>`;
    setTitle("CourseBrief");
    return;
  }
  const st = statusOf(item.status);
  const fee = item.green_fee?.weekend ?? item.green_fee?.weekday ?? null;
  const feeLabel = item.green_fee?.weekend != null ? t("common.weekend") : t("common.weekday");
  const tags = (item.tags ?? "").split("").filter((x) => TAG_LABEL[x]).slice(0, 3);
  const meta = [
    [item.sido, item.sigungu].filter(Boolean).join(" "),
    item.holes ? t("filter.holesValue", { n: item.holes }) : "",
    item.type && !UNKNOWN_TEXT.test(item.type) ? membership(item.type) : "",
  ].filter(Boolean).join(" · ");
  view.innerHTML = `<div class="embed-page">
    <a class="embed-card" href="https://coursebrief.pages.dev/c/${esc(item.id)}/" target="_blank" rel="noopener noreferrer">
      <span class="embed-head">
        <strong class="embed-name">${esc(item.name)}</strong>
        <span class="badge ${st.tone}">${esc(st.label)}</span>
      </span>
      <span class="embed-sub">${esc(meta)}</span>
      <span class="embed-fee">${fee != null
        ? `<span class="embed-fee-k">${esc(feeLabel)}</span><b>${won(fee)}</b><span class="embed-fee-from">~</span>`
        : `<span class="embed-fee-none">${esc(t("embed.unavailable"))}</span>`}</span>
      <span class="embed-tags">${tags.map((x) => `<span class="tag tone-${TAG_TONE[x] ?? "blue"}">${esc(TAG_LABEL[x])}</span>`).join("")}${
        item.slope?.value != null ? `<span class="tag">${esc(t("detail.slopeBadge", { n: item.slope.value }))}</span>` : ""}</span>
      <span class="embed-foot"><span class="embed-brand">CourseBrief</span>${esc(t("embed.viewDetail"))}</span>
    </a>
  </div>`;
  setTitle(`${item.name} — CourseBrief`);
}

/* ---------------- L1 — 언어 전환 ---------------- */

function wireLangMenu(): void {
  const details = document.querySelector<HTMLDetailsElement>("#lang-toggle");
  const menu = document.querySelector<HTMLElement>("#lang-menu");
  if (!details || !menu) return;
  const paint = (): void => {
    const cur = document.querySelector<HTMLElement>("#lang-current");
    // 일본어는 내부 코드(ja)는 그대로 두고 화면 표기만 JP 로 쓴다
    if (cur) cur.textContent = langOption().short;
    for (const btn of menu.querySelectorAll<HTMLButtonElement>("[data-lang-choice]")) {
      btn.setAttribute("aria-pressed", btn.dataset.langChoice === getLang() ? "true" : "false");
    }
  };
  paint();
  menu.addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;
    const btn = target.closest<HTMLButtonElement>("[data-lang-choice]");
    if (!btn) return;
    const code = btn.dataset.langChoice;
    if (code !== "ko" && code !== "en" && code !== "ja") return;
    details.open = false;
    setLang(code as Lang);
  });
  onLangChange((lang) => {
    paint();
    const status = document.querySelector<HTMLElement>("#lang-status");
    if (status) status.textContent = t("lang.changed", { label: langOption(lang).label });
    if (!state.index) return;
    // 상세는 같은 id 면 다시 그리지 않는다 — 언어가 바뀌면 강제로 다시 그린다
    renderedDetailId = null;
    const y = window.scrollY;
    buildStaticUI();
    void route().then(() => {
      requestAnimationFrame(() => window.scrollTo(0, y));
    });
  });
}

/* ---------------- 라우터 ---------------- */

type ViewName = "list" | "detail" | "page";
type NavName = "list" | "saved" | "alerts" | "rental" | "about";

function setTitle(title: string): void {
  document.title = title;
}

/** 화면 낭독기용 1줄 안내 — 토스트 대신 role=status */
function announceSaved(text: string): void {
  let node = document.getElementById("saved-status");
  if (!node) {
    node = document.createElement("span");
    node.id = "saved-status";
    node.className = "sr-only";
    node.setAttribute("role", "status");
    document.body.appendChild(node);
  }
  node.textContent = text;
}

function setNav(name: NavName): void {
  for (const a of document.querySelectorAll<HTMLElement>("[data-nav]")) {
    const on = a.dataset.nav === name;
    if (on) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }
}

function showView(name: ViewName): void {
  $<HTMLElement>("#view-list").hidden = name !== "list";
  $<HTMLElement>("#view-detail").hidden = name !== "detail";
  $<HTMLElement>("#view-page").hidden = name !== "page";
  // 화면 이름을 body 에 남긴다(인쇄·디버깅용). `data-view` 는 목록/지도 토글이 쓰므로 다른 이름을 쓴다.
  document.body.dataset.screen = name;
}

/** 화면 전환 뒤 제목(h1)으로 포커스를 옮겨 스크린리더·키보드 사용자가 새 화면을 인지하게 한다 */
function focusHeading(selector: string): void {
  const el = document.querySelector<HTMLElement>(selector);
  if (!el) return;
  el.setAttribute("tabindex", "-1");
  el.focus({ preventScroll: true });
}

let firstRoute = true;

async function route(): Promise<void> {
  const hash = (location.hash || "#/").replace(/^#/, "");
  // `#main` 같은 비경로 해시는 라우팅하지 않는다(건너뛰기 링크·앵커와 충돌 방지)
  if (hash && !hash.startsWith("/")) {
    document.getElementById(hash)?.scrollIntoView();
    return;
  }
  const anchorAt = hash.indexOf("#");
  const section = anchorAt >= 0 ? hash.slice(anchorAt + 1) : "";
  const path = (anchorAt >= 0 ? hash.slice(0, anchorAt) : hash).split("?")[0];

  // 임베드 화면을 빗어나면 앱 틀을 되돌린다
  if (!path.startsWith("/embed/")) document.body.classList.remove("is-embed");

  if (path.startsWith("/embed/")) {
    const id = decodeURIComponent(path.slice(7));
    document.body.classList.add("is-embed");
    showView("page");
    setNav("list");
    updateCompareBar();
    renderEmbed(id);
    firstRoute = false;
    return;
  }

  if (path.startsWith("/c/")) {
    const id = decodeURIComponent(path.slice(3));
    const needsRender = id !== renderedDetailId || $<HTMLElement>("#view-detail").hidden;
    showView("detail");
    setNav("list");
    if (needsRender) {
      await renderDetail(id);
      if (!firstRoute) focusHeading("#detail-title");
    } else if (section) {
      scrollToSection(section);
    }
    firstRoute = false;
    return;
  }
  renderedDetailId = null;
  sectionObserver?.disconnect();

  if (path === "/compare") {
    showView("page");
    setNav("list");
    await renderCompare(readHashQuery().get("ids") ?? "");
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }

  if (path === "/rental") {
    showView("page");
    setNav("rental");
    renderRental();
    updateCompareBar();
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  if (path === "/alerts") {
    showView("page");
    setNav("alerts");
    updateCompareBar();
    renderAlerts($<HTMLElement>("#view-page"));
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  if (path === "/saved") {
    showView("page");
    setNav("saved");
    updateCompareBar();
    await renderSaved();
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  if (path.startsWith("/prep/")) {
    const id = decodeURIComponent(path.slice(6));
    showView("page");
    setNav("list");
    updateCompareBar();
    await renderPrepPage(id, readHashQuery().get("d"));
    if (!firstRoute) focusHeading(".prep-title");
    firstRoute = false;
    return;
  }
  if (path === "/report") {
    showView("page");
    setNav("about");
    updateCompareBar();
    const index = getIndex();
    renderReport($<HTMLElement>("#view-page"), {
      repoUrl: REPO_URL,
      courses: index.courses.map((c) => ({ id: c.id, name: c.name, sido: c.sido, sigungu: c.sigungu })),
      initialId: readHashQuery().get("c") ?? "",
      initialField: readHashQuery().get("f") ?? "",
    });
    setTitle(t("title.report"));
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  if (path === "/admin-qa") {
    showView("page");
    setNav("about");
    updateCompareBar();
    if (isAdmin()) {
      await renderQa($<HTMLElement>("#view-page"), CONFIG.dataBase);
      setTitle("데이터 QA — CourseBrief");
    } else {
      $<HTMLElement>("#view-page").innerHTML = `<div class="page"><div class="state-box">
        <span class="state-icon">${icon("chart")}</span>
        <h1 class="state-title">관리자 모드에서 열리는 화면이에요</h1>
        <p class="state-desc">푸터의 <b>관리자</b> 버튼에서 비밀번호를 입력하면 채움률·낡은 값·파싱 실패를 볼 수 있어요.</p>
        <a class="btn" href="#/about">데이터 안내로</a></div></div>`;
      setTitle("데이터 QA — CourseBrief");
    }
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  if (path === "/about") {
    showView("page");
    setNav("about");
    renderAbout();
    updateCompareBar();
    if (!firstRoute) focusHeading(".page-title");
    firstRoute = false;
    return;
  }
  showView("list");
  setNav("list");
  applyHashQuery(readHashQuery());
  // 상세에서 돌아올 때는 보던 자리로, 아니면 목록 처음으로
  const targetY = state.pendingScroll;
  state.pendingScroll = null;
  await renderList({ reset: true });
  setTitle(t("title.list", { n: getIndex().dataset.counts.total.toLocaleString(getLang() === "ko" ? "ko-KR" : "en-US") }));
  if (!firstRoute) {
    focusHeading("#hero-title");
    // h1 포커스가 스크롤을 움직이는 브라우저가 있어 위치를 한 번 더 맞춘다
    const y = targetY ?? 0;
    requestAnimationFrame(() => window.scrollTo(0, y));
    if (targetY !== null) {
      // 브라우저가 해시 이동 뒤 늦게 스크롤을 되돌리는 경우까지 덮는다
      for (const delay of [120, 320]) setTimeout(() => window.scrollTo(0, targetY), delay);
    }
  }
  state.lastListHash = hashQueryFromState();
  firstRoute = false;
}

/* ---------------- 이벤트 ---------------- */

const DEBOUNCE_MS = 140;

function rerenderList(): void {
  state.shown = CONFIG.pageSize;
  syncHash();
  state.lastListHash = hashQueryFromState();
  void renderList({ reset: true });
}

function wire(): void {
  const q = $<HTMLInputElement>("#q");
  const qClear = $<HTMLButtonElement>("#q-clear");
  const onQuery = debounce(() => {
    state.q = q.value.trim();
    const onList = location.hash.replace(/^#/, "").split("?")[0] === "/";
    if (onList) rerenderList();
    else location.hash = hashQueryFromState(); // 라우터가 목록으로 이동하며 검색어를 적용한다
  }, DEBOUNCE_MS);
  q.addEventListener("input", () => {
    qClear.hidden = !q.value;
    onQuery();
  });
  qClear.addEventListener("click", () => {
    q.value = "";
    qClear.hidden = true;
    state.q = "";
    rerenderList();
    q.focus();
  });

  const selectFilters: Array<[string, "sido" | "type" | "holes" | "fee"]> = [
    ["#f-sido", "sido"], ["#f-type", "type"], ["#f-holes", "holes"], ["#f-fee", "fee"],
  ];
  for (const [selector, key] of selectFilters) {
    $<HTMLSelectElement>(selector).addEventListener("change", (ev) => {
      const target = ev.target;
      if (!(target instanceof HTMLSelectElement)) return;
      state.filters[key] = target.value;
      rerenderList();
    });
  }
  $<HTMLSelectElement>("#f-sort").addEventListener("change", (ev) => {
    const target = ev.target;
    if (!(target instanceof HTMLSelectElement)) return;
    state.filters.sort = isSortKey(target.value) ? target.value : "name";
    rerenderList();
  });
  $<HTMLElement>("#status-chips").addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;
    const btn = target.closest<HTMLButtonElement>(".chip");
    if (!btn) return;
    const st = btn.dataset.status;
    if (!isCourseStatus(st)) return;
    const on = state.filters.status.has(st);
    if (on) state.filters.status.delete(st);
    else state.filters.status.add(st);
    paintChips();
    rerenderList();
  });
  $<HTMLButtonElement>("#f-reset").addEventListener("click", () => resetFilters(true));
  $<HTMLButtonElement>("#more").addEventListener("click", () => {
    state.shown += CONFIG.pageSize;
    void renderList();
  });

  // 결과 요약·필터 칩·빈 상태의 동작은 위임으로 한 곳에서 처리한다
  document.addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;

    // 목록 / 지도 전환 — 토글 안의 버튼만 반응한다
    const viewBtn = target.closest<HTMLElement>(".view-toggle [data-view]");
    if (viewBtn) {
      const mode = viewBtn.dataset.view;
      if (mode === "list" || mode === "map") setViewMode(mode);
      return;
    }
    if (target.closest("#map-to-list")) {
      setViewMode("list");
      return;
    }
    // 플레이 조건 칩 — 여러 개를 고르면 모두 만족하는 구장만 남긴다
    const tagBtn = target.closest<HTMLElement>("[data-tag]");
    if (tagBtn) {
      const tag = tagBtn.dataset.tag;
      if (!tag) return;
      if (state.filters.tags.has(tag)) state.filters.tags.delete(tag);
      else state.filters.tags.add(tag);
      paintTagChips();
      rerenderList();
      return;
    }

    // L4 — 임베드 코드 모달
    const embedBtn = target.closest<HTMLElement>("[data-embed]");
    if (embedBtn) {
      ev.preventDefault();
      const id = embedBtn.dataset.embed;
      if (id) openEmbedDialog(id);
      return;
    }

    // 내 구장 저장(M4) — 이 브라우저에만 저장한다
    const favBtn = target.closest<HTMLElement>("[data-fav]");
    if (favBtn) {
      ev.preventDefault();
      const id = favBtn.dataset.fav;
      if (!id) return;
      const on = toggleFavorite(id);
      syncFavToggles(document);
      announceSaved(on ? t("saved.favAdded") : t("saved.favRemoved"));
      if (location.hash.startsWith("#/saved")) void renderSaved();
      return;
    }

    if (target.closest("#show-hidden")) {
      state.filters.status = new Set<CourseStatus>(Object.keys(STATUS) as CourseStatus[]);
      paintChips();
      rerenderList();
      return;
    }
    if (target.closest("#keep-search-reset")) {
      const q2 = state.q;
      state.filters = defaultFilters();
      state.q = q2;
      $<HTMLInputElement>("#q").value = q2;
      $<HTMLSelectElement>("#f-sido").value = "";
      $<HTMLSelectElement>("#f-type").value = "";
      $<HTMLSelectElement>("#f-holes").value = "";
      $<HTMLSelectElement>("#f-fee").value = "";
      $<HTMLSelectElement>("#f-sort").value = "name";
      paintChips();
      rerenderList();
      return;
    }
    if (target.closest("#empty-reset")) {
      resetFilters(true);
      return;
    }
    if (target.closest("#empty-status")) {
      state.filters.status = new Set<CourseStatus>(Object.keys(STATUS) as CourseStatus[]);
      paintChips();
      rerenderList();
      return;
    }
    const clear = target.closest<HTMLElement>("[data-clear]");
    if (clear) {
      const key = clear.dataset.clear;
      if (key === "q") {
        state.q = "";
        $<HTMLInputElement>("#q").value = "";
        $<HTMLButtonElement>("#q-clear").hidden = true;
      } else if (key === "sido" || key === "type" || key === "holes" || key === "fee") {
        state.filters[key] = "";
        $<HTMLSelectElement>(`#f-${key}`).value = "";
      } else if (key === "sort") {
        state.filters.sort = "name";
        $<HTMLSelectElement>("#f-sort").value = "name";
      } else if (key === "status") {
        state.filters.status = new Set<CourseStatus>(["operating"]);
        paintChips();
      } else if (key && key.startsWith("tag:")) {
        state.filters.tags.delete(key.slice(4));
        paintTagChips();
      }
      rerenderList();
      return;
    }

    // 카드 → 상세로 갈 때 목록 스크롤 위치를 기억한다
    const card = target.closest<HTMLAnchorElement>("a[data-card]");
    if (card) state.pendingScroll = window.scrollY;

    // '목록' 링크는 떠날 때의 필터 해시로 돌아가고, 보던 스크롤 위치도 그대로 복원한다.
    // 해시 내비게이션은 브라우저가 스크롤을 다시 계산하므로 pushState + 직접 라우팅으로 처리한다.
    const back = target.closest<HTMLAnchorElement>("[data-back]");
    if (back) {
      const href = back.getAttribute("href") || "#/";
      if (href !== location.hash) {
        ev.preventDefault();
        const y = state.pendingScroll;
        history.pushState(null, "", href);
        void route().then(() => {
          if (y === null) return;
          requestAnimationFrame(() => window.scrollTo(0, y));
          setTimeout(() => window.scrollTo(0, y), 140);
        });
        return;
      }
    }

    // 같은 영역을 다시 누르면 해시가 그대로라 hashchange 가 없다 — 직접 스크롤한다
    const link = target.closest<HTMLAnchorElement>(".section-nav a");
    const href = link?.getAttribute("href");
    if (link && href && href === location.hash) {
      ev.preventDefault();
      scrollToSection(href.slice(href.lastIndexOf("#") + 1));
    }
  });

  // 건너뛰기 링크 — 해시를 바꾸면 해시 라우터가 목록으로 되돌리므로 직접 포커스만 옮긴다
  document.getElementById("skip-link")?.addEventListener("click", (ev) => {
    ev.preventDefault();
    const main = $<HTMLElement>("#main");
    main.focus();
    main.scrollIntoView();
  });

  wireSearchDialog();
  wireFilterDetails();
  wireShortcuts();
  wireLangMenu();
  wireEmbedDialog();
}

function wireSearchDialog(): void {
  const dialog = $<HTMLDialogElement>("#search-dialog");
  const input = $<HTMLInputElement>("#search-input");
  const open = $<HTMLButtonElement>("#search-open");
  const close = (): void => {
    if (dialog.open) dialog.close();
    else dialog.removeAttribute("open");
  };
  open.addEventListener("click", () => {
    input.value = state.q || $<HTMLInputElement>("#q").value;
    openModal(dialog, input);
    input.select();
  });
  $<HTMLButtonElement>("#search-cancel").addEventListener("click", close);
  $<HTMLFormElement>("#search-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const text = input.value.trim();
    state.q = text;
    $<HTMLInputElement>("#q").value = text;
    $<HTMLButtonElement>("#q-clear").hidden = !text;
    close();
    if (location.hash.replace(/^#/, "").split("?")[0] === "/") rerenderList();
    else location.hash = hashQueryFromState();
  });
  dialog.addEventListener("close", () => silentFocus(open));
}

/** 좁은 화면에서는 필터를 접어 두고, 넓은 화면에서는 펼쳐 둔다 */
function wireFilterDetails(): void {
  const details = $<HTMLDetailsElement>("#filter-details");
  const wide = window.matchMedia("(min-width: 900px)");
  // 첫 페인트 전 상태는 index.html 인라인 스크립트가 정한다. 여기서는 창 폭이 바뀔 때만 맞춘다.
  wide.addEventListener("change", () => { if (wide.matches) details.open = true; });
}

function wireShortcuts(): void {
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "/" || ev.metaKey || ev.ctrlKey || ev.altKey) return;
    const target = ev.target;
    if (target instanceof HTMLElement) {
      const tag = target.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || target.isContentEditable) return;
    }
    ev.preventDefault();
    const onList = !$<HTMLElement>("#view-list").hidden;
    if (onList) $<HTMLInputElement>("#q").focus();
    else $<HTMLButtonElement>("#search-open").click();
  });
}

function resetFilters(scrollTop: boolean): void {
  state.filters = defaultFilters();
  state.q = "";
  $<HTMLInputElement>("#q").value = "";
  $<HTMLButtonElement>("#q-clear").hidden = true;
  $<HTMLSelectElement>("#f-sido").value = "";
  $<HTMLSelectElement>("#f-type").value = "";
  $<HTMLSelectElement>("#f-holes").value = "";
  $<HTMLSelectElement>("#f-fee").value = "";
  $<HTMLSelectElement>("#f-sort").value = "name";
  paintChips();
  if (scrollTop) window.scrollTo({ top: 0, behavior: "smooth" });
  rerenderList();
}

/**
 * 관리자 모드를 켜고 끄면 화면을 다시 그린다 — 출처 노출과 푸터·기준일 표기가 모드에 따라 다르다.
 */
function reRenderForAdmin(): void {
  if (!state.index) return;
  const y = window.scrollY;
  paintFooterMeta();
  void route().then(() => {
    requestAnimationFrame(() => window.scrollTo(0, y));
  });
}

/** 주소·좌표·공유 링크 복사 — 값이 길어 손으로 옮기기 번거로운 짧은 글을 한 번에 */
function wireCopyButtons(): void {
  document.addEventListener("click", (ev) => {
    const target = ev.target instanceof Element ? ev.target.closest<HTMLElement>("[data-copy]") : null;
    if (!target) return;
    const text = target.dataset.copy ?? "";
    if (!text) return;
    ev.preventDefault();
    const label = target.dataset.copyLabel ?? t("common.content");
    void copyText(text).then((ok) =>
      announceSaved(ok ? t("common.copyDone", { label }) : t("common.copyFail", { label })),
    );
  });
}

try { history.scrollRestoration = "manual"; } catch { /* 지원하지 않는 브라우저 */ }

initTheme();
initAdmin(reRenderForAdmin);
// L1 — 첫 페인트 뒤 고정 마크업의 문구를 선택한 언어로 바꿔 단다(한국어면 그대로)
applyStaticI18n(document);
wire();
wireCopyButtons();
void boot();
