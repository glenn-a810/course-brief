/**
 * H1. 라운드 총비용 계산기
 *
 * 상세 페이지 `01 요금 · 예약` 의 요금 카드 바로 아래에 붙는다.
 * 데이터 규칙을 그대로 상속한다:
 *  - 없는 값은 '미확인'이며 0원이 아니다. 계산에서 빼고, 뺐다는 사실을 화면에 적는다.
 *  - 카트비는 청구 단위(1인당·팀당·그린피 포함·미확인)를 구분해 계산한다. 1인당이면 인원수를 곱하고,
 *    팀당이면 1회, 그린피에 포함이면 0원, 미확인은 합계에서 빼고 그 사실을 카드에 밝힌다.
 *  - 캐디피는 팀(4인 1팀) 기준 1회 청구로 계산하고, 그 가정을 카드에 밝힌다.
 *  - 2·3·5인은 '4인 요금이 적용되는 곳'이 많아 계산값과 함께 원문을 병기한다.
 *  - 그린피는 **공식 요금표**와 **부킹 채널 관측 최저가**를 섞지 않는다. 기준을 골라
 *    그 기준 안에서만 계산하고, 한쪽에만 있는 요일은 다른 기준을 권하는 한 줄로 안내한다.
 *  - 요금 기준 홀수(`fee.holes`)를 따른다. 9·12홀 구장의 1인 요금을 18홀 요금처럼 계산하지 않고,
 *    홀수 기준을 확인하지 못한 구장(`fee.holes === null`)은 홀수를 쓰지 않고 금액만 계산한다.
 */
import { cleanNote, shareOrCopy, won } from "./text.js";
import { esc } from "./util.js";
import { icon } from "./icons.js";
import { t } from "./i18n.js";
import { cartCost, normalizeCartUnit, type CartUnit } from "../../shared/pricing.js";

export type PlayerCount = 2 | 3 | 4 | 5;
export type PlayerState = "yes" | "conditional" | "no" | "unknown";
export type CostDay = "weekday" | "weekend";
/** 그린피 기준 — 공식 요금표(`official`) 또는 부킹 채널 관측 최저가(`market`) */
export type FeeBasisKey = "official" | "market";

export interface PlayerInfo {
  state: PlayerState;
  /** 데이터 원문(확인된 경우에만). 카드에 그대로 병기한다 */
  text: string;
}

export interface NineHoleFees {
  weekday: number | null;
  weekend: number | null;
  cart: number | null;
}

/** 한 기준의 1인 18홀 그린피 — 요일별로 따로 둔다 */
export interface DayFees {
  weekday: number | null;
  weekend: number | null;
}

export interface CostModel {
  id: string;
  name: string;
  /** 기준별 그린피. 공식 요금표는 official 칸에만, 관측 최저가는 market 칸에만 넣는다 */
  fees: Record<FeeBasisKey, DayFees>;
  /** 기준별 확인일(화면 표기용, 모르면 빈 문자열) */
  checkedAt: Record<FeeBasisKey, string>;
  /** 기본 기준 — 공식 요금표가 있으면 official, 관측 최저가만 있으면 market */
  defaultBasis: FeeBasisKey;
  /**
   * 그린피 금액이 매겨진 라운드 홀수 — 18홀(표준) 또는 9·12·8·6홀.
   * `null` 이면 요금표에 홀수 기준이 없어 확인하지 못한 값이라 화면에 홀수를 쓰지 않는다.
   */
  feeHoles: number | null;
  cart: number | null;
  /** 카트비 청구 단위 — 1인당(per_person) / 팀당(per_team) / 그린피 포함(included) / 미확인(unknown) */
  cartUnit: CartUnit;
  cartNote: string;
  caddie: number | null;
  caddieNote: string;
  caddieNone: boolean;
  players: Record<PlayerCount, PlayerInfo>;
  nine: NineHoleFees;
  note: string;
}

interface CostState {
  basis: FeeBasisKey;
  players: PlayerCount;
  day: CostDay;
  /** 지금 계산 중인 라운드 홀수 — 기본은 요금 기준 홀수, 9홀 요금이 따로 있으면 9로 내려간다 */
  holes: number;
  cart: boolean;
  caddie: boolean;
}

const BASIS_ORDER: FeeBasisKey[] = ["official", "market"];

const PLAYER_ORDER: PlayerCount[] = [2, 3, 4, 5];
const PLAYER_STATE_LABEL: Record<PlayerState, string> = {
  get yes() { return t("common.yes"); },
  get conditional() { return t("common.conditional"); },
  get no() { return t("common.no"); },
  get unknown() { return t("common.unknown"); },
};

/* ---------------- 9홀 요금 읽기 ---------------- */

function firstAmount(text: string): number | null {
  const m = /([0-9][0-9,]{2,})/.exec(text);
  if (!m) return null;
  const v = Number(m[1].replace(/,/g, ""));
  return Number.isFinite(v) && v > 0 ? v : null;
}

function labelled(text: string, labels: string, gap = 10): number | null {
  const re = new RegExp(`(?:${labels})[^0-9]{0,${gap}}([0-9][0-9,]{2,})`);
  const m = re.exec(text);
  if (!m) return null;
  const v = Number(m[1].replace(/,/g, ""));
  return Number.isFinite(v) && v > 0 ? v : null;
}

/**
 * 공식 요금 문장에서 9홀 요금만 읽는다.
 * 18홀 요금을 9홀로 나누는 추정은 하지 않는다(그런 값은 데이터가 아니다).
 * 인식하지 못하면 null 로 두고 화면에서 9홀 토글을 잠근다.
 */
export function parseNineHole(
  greenDetail: string | null | undefined,
  cartDetail: string | null | undefined,
): NineHoleFees {
  const none: NineHoleFees = { weekday: null, weekend: null, cart: null };
  let weekday: number | null = null;
  let weekend: number | null = null;
  if (greenDetail) {
    const at = greenDetail.indexOf("9홀");
    if (at >= 0) {
      const tail = greenDetail.slice(at, at + 160);
      const seg = tail.split(/[.。\n]/)[0] ?? tail;
      weekday = labelled(seg, "주중|평일");
      weekend = labelled(seg, "주말|공휴일");
    }
  }
  let cart: number | null = null;
  if (cartDetail) {
    const at = cartDetail.indexOf("9홀");
    if (at >= 0) cart = firstAmount(cartDetail.slice(at, at + 40));
  }
  return {
    weekday: weekday ?? null,
    weekend: weekend ?? null,
    cart: cart ?? null,
  };
}

/* ---------------- 계산 ---------------- */

interface CostLine {
  label: string;
  detail: string;
  amount: number | null;
  excluded: boolean;
}

interface CostResult {
  lines: CostLine[];
  total: number | null;
  perPerson: number | null;
  excludedLabels: string[];
  unitGreen: number | null;
  cartPrice: number | null;
}

/** 값이 하나라도 있는 기준인가 — 없는 기준은 버튼을 세우지 않는다 */
function hasFees(pair: DayFees | undefined): boolean {
  return pair != null && (pair.weekday != null || pair.weekend != null);
}

/** 화면에 세울 수 있는 기준(요일 값이 하나라도 있는 것) */
function availableBases(model: CostModel): FeeBasisKey[] {
  return BASIS_ORDER.filter((basis) => hasFees(model.fees[basis]));
}

/** 9홀 1회 요금이 따로 확인된 구장인가 — 표준 라운드가 18홀인 구장에서만 토글을 낸다 */
function nineOption(model: CostModel, st: CostState): boolean {
  return model.feeHoles === 18 && st.basis === "official" && model.nine[st.day] != null;
}

/** 지금 고른 9홀이 '요금 기준 18홀 구장의 9홀 1회' 인가 — 그때만 9홀 요금을 따로 쓴다 */
function nineSelected(model: CostModel, st: CostState): boolean {
  return st.holes === 9 && model.feeHoles === 18;
}

/**
 * 화면에 밝힐 기준 홀수 — 관측 최저가는 9홀·조인 상품까지 섞인 최저가라 홀수 조건을 알 수 없다.
 * 공식 요금표가 표준 18홀이면 지금까지처럼 18홀로 두고, 9·12홀 구장은 '미확인'으로 둔다.
 */
function shownHoles(model: CostModel, st: CostState): number | null {
  if (st.basis !== "official") return model.feeHoles === 18 ? 18 : null;
  return nineSelected(model, st) ? 9 : model.feeHoles;
}

function greenUnit(model: CostModel, st: CostState): number | null {
  // 9홀 요금은 공식 요금표 원문에서만 읽는다 — 관측 최저가는 9홀 실거래가가 아니다
  if (nineSelected(model, st)) return st.basis === "official" ? model.nine[st.day] : null;
  return model.fees[st.basis][st.day];
}

function compute(model: CostModel, st: CostState): CostResult {
  const unitGreen = greenUnit(model, st);
  const green = unitGreen != null ? unitGreen * st.players : null;
  // 9홀 카트는 18홀 카트와 다른 요금이라, 따로 확인된 값이 없으면 미확인으로 둔다
  const cartPrice = nineSelected(model, st) ? model.nine.cart : model.cart;
  const cartUnit = normalizeCartUnit(model.cartUnit);
  const caddiePrice = model.caddieNone ? 0 : model.caddie;

  const excludedLabels: string[] = [];
  const lines: CostLine[] = [
    {
      label: t("cost.green"),
      detail: unitGreen != null ? `${t("cost.playersN", { n: st.players })} × ${won(unitGreen)}` : t("cost.perPersonUnknown", { n: st.players }),
      amount: green,
      excluded: false,
    },
  ];

  if (cartUnit === "included") {
    // 그린피에 카트비가 포함 — 따로 더하지 않는다
    lines.push({ label: t("cost.optCart"), detail: t("cost.includedInGreen"), amount: 0, excluded: false });
  } else if (!st.cart) {
    lines.push({ label: t("cost.optCart"), detail: t("cost.notIncluded"), amount: 0, excluded: false });
  } else if (cartPrice == null || cartUnit === "unknown") {
    excludedLabels.push(nineSelected(model, st) ? t("cost.cart9") : t("cost.optCart"));
    lines.push({
      label: t("cost.optCart"),
      detail: cartUnit === "unknown" && cartPrice != null ? t("cost.unitUnknown") : t("common.unknown"),
      amount: null,
      excluded: true,
    });
  } else {
    const amount = cartCost(cartPrice, cartUnit, st.players);
    const detail = cartUnit === "per_person"
      ? t("cost.perPersonTimes", { n: st.players, price: won(cartPrice) })
      : t("cost.teamOnce");
    lines.push({ label: t("cost.optCart"), detail, amount, excluded: amount == null });
    if (amount == null) excludedLabels.push(t("cost.optCart"));
  }

  if (model.caddieNone) {
    lines.push({ label: t("cost.optCaddie"), detail: t("fee.noCaddie"), amount: 0, excluded: false });
  } else if (!st.caddie) {
    lines.push({ label: t("cost.optCaddie"), detail: t("cost.notIncluded"), amount: 0, excluded: false });
  } else if (caddiePrice == null) {
    excludedLabels.push(t("cost.optCaddie"));
    lines.push({ label: t("cost.optCaddie"), detail: t("common.unknown"), amount: null, excluded: true });
  } else {
    lines.push({ label: t("cost.optCaddie"), detail: t("cost.teamOnce"), amount: caddiePrice, excluded: false });
  }

  const total = green == null ? null : lines.reduce((a, l) => a + (l.amount ?? 0), 0);
  return {
    lines,
    total,
    perPerson: total == null ? null : Math.round(total / st.players),
    excludedLabels,
    unitGreen,
    cartPrice,
  };
}

function initialState(model: CostModel): CostState {
  const bases = availableBases(model);
  // 기본값: 공식 요금표가 있으면 공식, 관측 최저가만 있으면 관측(모델이 정해 준다)
  const basis = bases.includes(model.defaultBasis) ? model.defaultBasis : bases[0] ?? "official";
  const pair = model.fees[basis];
  const day: CostDay = pair.weekday != null ? "weekday" : "weekend";
  return {
    basis,
    players: 4,
    day,
    // 요금이 매겨진 홀수로 시작한다 — 9홀 구장의 9홀 요금을 18홀로 계산하지 않는다
    holes: model.feeHoles ?? 18,
    cart: model.cart != null || model.cartUnit === "included",
    caddie: model.caddie != null && !model.caddieNone,
  };
}

function dayLabel(day: CostDay): string {
  return day === "weekday" ? t("common.weekday") : t("common.weekend");
}

/** 카드 아래 출처 줄에 쓰는 긴 이름 — "공식 요금표 기준 …" */
function basisLongLabel(basis: FeeBasisKey): string {
  return basis === "official" ? t("common.official") : t("common.marketLong");
}

/** 기준 버튼에 들어가는 짧은 이름 — 좁은 칸에서도 한 줄에 서야 한다 */
function basisShortLabel(basis: FeeBasisKey): string {
  return basis === "official" ? t("cost.basisOfficial") : t("cost.basisMarket");
}

/** 정산·공유에 쓰는 한 줄 요약 */
export function settlementText(model: CostModel, st: CostState): string {
  const r = compute(model, st);
  const opts: string[] = [];
  if (st.cart && r.cartPrice != null) opts.push(t("cost.optCart"));
  if (model.caddieNone) opts.push(t("fee.noCaddie"));
  else if (st.caddie && model.caddie != null) opts.push(t("cost.optCaddie"));
  const basisHoles = shownHoles(model, st);
  const holes = basisHoles == null ? "" : ` ${t("filter.holesValue", { n: st.holes })}`;
  const head = `${model.name} · ${t("cost.playersN", { n: st.players })} ${dayLabel(st.day)}${holes} · ${basisShortLabel(st.basis)}`;
  if (r.total == null || r.perPerson == null) {
    return `${head} · ${t("cost.totalPending")}`;
  }
  return `${head} · ${t("cost.teamTotal")} ${won(r.total)} · ${t("cost.perPerson")} ${won(r.perPerson)}${opts.length ? ` (${opts.join("·")})` : ""}`;
}

/* ---------------- 화면 ---------------- */

function segButton(
  label: string,
  sub: string,
  pressed: boolean,
  attrs: string,
  disabled = false,
): string {
  return `<button type="button" class="seg-btn${pressed ? " is-on" : ""}"${attrs} aria-pressed="${pressed}"
    ${disabled ? "disabled" : ""}><span class="seg-main">${esc(label)}</span>${
    sub ? `<span class="seg-sub">${esc(sub)}</span>` : ""
  }</button>`;
}

function playersHTML(model: CostModel, st: CostState): string {
  // 확인되지 않은(unknown) 인원은 버튼으로 띄우지 않는다 — '미확인' 라벨 대신 칸을 숨긴다.
  // 4인은 항상 보이고, 가능·불가가 확인된 인원만 같은 줄에 세운다.
  const shown = PLAYER_ORDER.filter((n) => n === 4 || model.players[n].state !== "unknown");
  if (shown.length === 1) {
    return fixedRow(t("cost.players"), t("cost.playersN", { n: 4 }), t("cost.base"));
  }
  const buttons = shown.map((n) => {
    const info = model.players[n];
    const pressed = st.players === n;
    const disabled = info.state === "no";
    const sub = n === 4 ? t("cost.base") : PLAYER_STATE_LABEL[info.state];
    const cls = info.state === "no" ? " is-blocked" : "";
    return `<button type="button" class="seg-btn${pressed ? " is-on" : ""}${cls}" data-cost-players="${n}"
      aria-pressed="${pressed}"${disabled ? " disabled" : ""}><span class="seg-main">${esc(t("cost.playersN", { n }))}</span>${
      sub ? `<span class="seg-sub">${esc(sub)}</span>` : ""
    }</button>`;
  }).join("");
  return `<div class="calc-row">
    <span class="calc-label">${esc(t("cost.players"))}</span>
    <div class="seg${shown.length === 4 ? " seg-4" : ""}" role="group" aria-label="${esc(t("cost.playersAria"))}">${buttons}</div>
  </div>`;
}

function playerNoteHTML(model: CostModel, st: CostState): string {
  const info = model.players[st.players];
  if (st.players === 4 && info.state !== "no") {
    return info.text ? `<p class="calc-hint">${esc(t("cost.hintNote", { text: info.text }))}</p>` : "";
  }
  const parts: string[] = [];
  if (info.state === "unknown") parts.push(t("cost.hintUnknown", { n: st.players }));
  if (info.state === "no") parts.push(t("cost.hintNo", { n: st.players }));
  if (info.state === "conditional") parts.push(t("cost.hintConditional", { n: st.players }));
  if (st.players !== 4) parts.push(t("cost.hintCommon"));
  if (info.text) parts.push(t("cost.hintRaw", { text: info.text }));
  return parts.length ? `<p class="calc-hint">${esc(parts.join(" "))}</p>` : "";
}

/** 옵션이 하나뿐인 줄 — 버튼 대신 고정 표시(값을 눌러 바꿀 것이 없다) */
function fixedRow(label: string, main: string, sub = ""): string {
  return `<div class="calc-row">
    <span class="calc-label">${esc(label)}</span>
    <div class="calc-fixed"><b>${esc(main)}</b>${sub ? `<span class="calc-fixed-sub">${esc(sub)}</span>` : ""}</div>
  </div>`;
}

/**
 * 기준 버튼 아래 작은 값 — 지금 고른 요일·홀수에서 그 기준이 내는 1인 요금.
 * 값이 없으면 '미확인'을 세운다(빈 칸으로 두면 오류처럼 보인다).
 */
function basisSubPrice(model: CostModel, st: CostState, basis: FeeBasisKey): string {
  // 9홀 1회 요금은 공식 요금표 원문에만 있다 — 다른 기준 버튼은 '미확인'으로 선다
  const value = nineSelected(model, st)
    ? (basis === "official" ? model.nine[st.day] : null)
    : model.fees[basis][st.day];
  return won(value) || t("common.unknown");
}

/**
 * 요금 기준 전환 — 공식 요금표와 부킹 채널 관측 최저가를 나란히 세운다.
 *  - 둘 다 있으면 토글로, 한쪽만 있으면 그 기준으로만 계산한다는 것을 고정 표시로 밝힌다.
 *  - 버튼 한가운데 아래에는 지금 고른 요일의 1인 요금을 세워, 바꿀 때 차이가 바로 보이게 한다.
 */
function basisHTML(model: CostModel, st: CostState): string {
  const bases = availableBases(model);
  if (bases.length < 2) {
    const only = bases[0] ?? st.basis;
    return fixedRow(
      t("cost.basis"),
      basisShortLabel(only),
      only === "market" ? t("cost.basisOnlyMarket") : t("cost.basisOnlyOfficial"),
    );
  }
  const buttons = bases.map((basis) =>
    // 그 기준·그 선택에서 나오는 1인 요금을 세운다 — 9홀은 공식 요금표에만 값이 있다
    segButton(
      basisShortLabel(basis),
      basisSubPrice(model, st, basis),
      st.basis === basis,
      ` data-cost-basis="${basis}"`,
    ),
  ).join("");
  return `<div class="calc-row">
    <span class="calc-label">${esc(t("cost.basis"))}</span>
    <div class="seg" role="group" aria-label="${esc(t("cost.basisAria"))}">${buttons}</div>
  </div>`;
}

function dayHTML(model: CostModel, st: CostState): string {
  const pair = model.fees[st.basis];
  const dayValue = (day: CostDay): number | null => (nineSelected(model, st) ? model.nine[day] : pair[day]);
  // 확인된 요금이 있는 요일만 버튼으로 띄운다. 하나뿐이면 버튼 대신 고정 표시.
  const days = (["weekday", "weekend"] as CostDay[]).filter((d) => dayValue(d) != null);
  let dayRow = "";
  let dayHint = "";
  if (days.length === 1) {
    dayRow = fixedRow(t("cost.day"), dayLabel(days[0]), won(dayValue(days[0]) as number));
    // 한 요일만 있는 기준 — 반대쪽 기준에 그 요일이 있으면 "기준을 바꾸면 볼 수 있다"고 알린다
    const missing: CostDay = days[0] === "weekday" ? "weekend" : "weekday";
    const other = BASIS_ORDER.find((b) => b !== st.basis && model.fees[b][missing] != null);
    if (other != null) {
      const hintText = other === "market"
        ? t("cost.hintDayOfficialMissing", { day: dayLabel(missing) })
        : t("cost.hintDayMarketMissing", { day: dayLabel(missing) });
      dayHint = `<p class="calc-hint">${esc(hintText)}</p>`;
    }
  } else if (days.length > 1) {
    const buttons = days.map((day) =>
      segButton(dayLabel(day), won(dayValue(day) as number), st.day === day, ` data-cost-day="${day}"`),
    ).join("");
    dayRow = `<div class="calc-row">
      <span class="calc-label">${esc(t("cost.day"))}</span>
      <div class="seg" role="group" aria-label="${esc(t("cost.dayAria"))}">${buttons}</div>
    </div>`;
  } else {
    dayRow = fixedRow(t("cost.day"), t("common.unknown"));
  }
  // 홀수 줄 — 요금 기준 홀수로 고정하고, 9홀 요금이 따로 확인된 구장만 9홀 토글을 낸다.
  // 요금표에 홀수 기준이 없으면(미확인) 18홀을 세우지 않고 '홀수 미확인'으로 둔다.
  const nineOk = nineOption(model, st);
  const basisHoles = shownHoles(model, st);
  let holesRow: string;
  let holesHint = "";
  if (basisHoles == null) {
    holesRow = fixedRow(t("cost.holes"), t("cost.holesUnknown"));
    // 기준에 따라 갈린다 — 관측 최저가는 홀수 조건을 모르는 가격이라 요금표 안내를 쓰지 않는다
    holesHint = `<p class="calc-hint">${esc(st.basis === "market" ? t("cost.hintMarketHoles") : t("cost.hintHolesUnknown"))}</p>`;
  } else if (nineOk) {
    holesRow = `<div class="calc-row">
      <span class="calc-label">${esc(t("cost.holes"))}</span>
      <div class="seg" role="group" aria-label="${esc(t("cost.holesAria"))}">${
        [basisHoles, 9].map((h) =>
          segButton(t("filter.holesValue", { n: h }), "", st.holes === h, ` data-cost-holes="${h}"`),
        ).join("")
      }</div>
    </div>`;
  } else {
    holesRow = fixedRow(t("cost.holes"), t("filter.holesValue", { n: basisHoles }));
  }
  return dayRow + dayHint + holesRow + holesHint;
}

function optionsHTML(model: CostModel, st: CostState): string {
  // 요금이 확인된 옵션만 토글로 낸다 — '미확인' 달린 토글은 눌러도 합계가 달라지지 않아 소음만 된다.
  // 빠진 항목은 합계 아래 안내 문구(cost.noteNoCart·cost.noteNoCaddie·cost.note9)가 설명한다.
  const cartPrice = nineSelected(model, st) ? model.nine.cart : model.cart;
  const opt = (key: "cart" | "caddie", label: string, value: string, on: boolean, disabled: boolean): string =>
    `<button type="button" class="opt${on ? " is-on" : ""}" data-cost-opt="${key}" aria-pressed="${on}"${
      disabled ? " disabled" : ""
    }>
      <span class="opt-check" aria-hidden="true">${icon("check")}</span>
      <span class="opt-label">${esc(label)}</span>
      <span class="opt-value">${esc(value)}</span>
    </button>`;
  const rows: string[] = [];
  const unit = normalizeCartUnit(model.cartUnit);
  if (unit === "included") {
    rows.push(opt("cart", t("cost.optCart"), t("cost.includedInGreen"), true, true));
  } else if (cartPrice != null) {
    const value = unit === "per_person"
      ? t("cost.perPersonValue", { n: won(cartPrice) })
      : unit === "unknown" ? t("cost.unitUnknown") : t("cost.perTeamValue", { n: won(cartPrice) });
    rows.push(opt("cart", t("cost.optCart"), value, st.cart, false));
  }
  if (model.caddieNone) {
    rows.push(opt("caddie", t("cost.optCaddie"), t("fee.noCaddie"), false, true));
  } else if (model.caddie != null) {
    rows.push(opt("caddie", t("cost.optCaddie"), t("cost.perTeamValue", { n: won(model.caddie) }), st.caddie, false));
  }
  return rows.length ? `<div class="calc-opts">${rows.join("")}</div>` : "";
}

function totalHTML(model: CostModel, st: CostState, r: CostResult): string {
  if (r.total == null || r.perPerson == null) {
    return `<div class="calc-total">
      <p class="calc-total-empty">${esc(t("cost.totalEmpty", { day: dayLabel(st.day), holes: st.holes }))}</p>
    </div>`;
  }
  const caption = r.excludedLabels.length
    ? `<p class="calc-total-caption">${esc(t("cost.captionExcluded", { labels: r.excludedLabels.join("·") }))}</p>`
    : `<p class="calc-total-caption">${esc(t("cost.captionTeam"))}</p>`;
  return `<div class="calc-total">
    ${caption}
    <div class="calc-total-row">
      <span class="calc-total-label">${esc(t("cost.teamTotal"))}</span>
      <strong class="calc-total-value">${won(r.total)}</strong>
    </div>
    <div class="calc-total-row is-sub">
      <span class="calc-total-label">${esc(t("cost.perPerson"))}</span>
      <span class="calc-total-per">${won(r.perPerson)}</span>
    </div>
  </div>`;
}

function notesHTML(model: CostModel, st: CostState, r: CostResult): string {
  const notes: string[] = [];
  if (st.players === 5 && model.cart != null) {
    notes.push(t("cost.note5"));
  }
  if (nineSelected(model, st) && model.nine.cart == null) {
    notes.push(t("cost.note9"));
  }
  if (model.cart == null && model.cartUnit !== "included" && !nineSelected(model, st)) {
    notes.push(t("cost.noteNoCart"));
  }
  const cartNow = nineSelected(model, st) ? model.nine.cart : model.cart;
  if (model.cartUnit === "unknown" && cartNow != null) {
    notes.push(t("cost.noteCartUnitUnknown"));
  }
  if (model.caddie == null && !model.caddieNone) {
    notes.push(t("cost.noteNoCaddie"));
  }
  if (model.note) notes.push(model.note);
  notes.push(t("cost.noteTax"));
  const checked = model.checkedAt[st.basis];
  const basisHoles = shownHoles(model, st);
  const srcLine = basisHoles == null
    ? t("cost.srcLineUnknown", { src: basisLongLabel(st.basis) })
    : t("cost.srcLine", { src: basisLongLabel(st.basis), holes: basisHoles });
  const src = `<p class="calc-src">${esc(srcLine)}${checked ? esc(t("cost.srcChecked", { date: checked })) : ""}</p>`;
  return `${src}<ul class="calc-notes">${notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ul>`;
}

function cardHTML(model: CostModel, st: CostState, status: string): string {
  const r = compute(model, st);
  return `<div class="calc" aria-labelledby="calc-title-${esc(model.id)}">
    <div class="calc-head">
      <div>
        <span class="calc-eyebrow">${esc(t("cost.eyebrow"))}</span>
        <h3 class="calc-title" id="calc-title-${esc(model.id)}">${esc(t("cost.title"))}</h3>
        <p class="calc-desc">${esc(t("cost.desc"))}</p>
      </div>
      <span class="calc-badge">${icon("card")}${esc(t("cost.badge"))}</span>
    </div>
    <div class="calc-controls">
      ${basisHTML(model, st)}
      ${st.basis === "market" ? `<p class="calc-hint">${esc(t("cost.hintMarket"))}</p>` : ""}
      ${playersHTML(model, st)}
      ${playerNoteHTML(model, st)}
      ${dayHTML(model, st)}
      ${optionsHTML(model, st)}
    </div>
    <dl class="calc-lines">
      ${r.lines.map((l) => `<div class="calc-line${l.excluded ? " is-excluded" : ""}">
        <dt>${esc(l.label)}<span class="calc-line-detail">${esc(l.detail)}</span></dt>
        <dd>${l.amount == null ? `<span class="calc-unknown">${esc(t("common.unknown"))}</span>` : won(l.amount)}</dd>
      </div>`).join("")}
    </dl>
    ${totalHTML(model, st, r)}
    ${notesHTML(model, st, r)}
    <div class="calc-actions">
      <button type="button" class="btn btn-sm" data-cost-act="copy">${icon("copy")}${esc(t("cost.copySettlement"))}</button>
      <button type="button" class="btn btn-ghost btn-sm" data-cost-act="share">${icon("external")}${esc(t("common.share"))}</button>
      <span class="calc-status" role="status">${esc(status)}</span>
    </div>
  </div>`;
}

/** 계산기 카드를 붙이고 조작을 연결한다. 상태는 이 카드 안에서만 산다(URL 에 넣지 않는다). */
export function mountCostCard(container: HTMLElement, model: CostModel): void {
  const st = initialState(model);
  let status = "";
  let statusTimer: ReturnType<typeof setTimeout> | undefined;

  const draw = (): void => {
    container.innerHTML = cardHTML(model, st, status);
  };

  const announce = (text: string): void => {
    status = text;
    if (statusTimer) clearTimeout(statusTimer);
    statusTimer = setTimeout(() => {
      status = "";
      const node = container.querySelector<HTMLElement>(".calc-status");
      if (node) node.textContent = "";
    }, 3200);
  };

  container.addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;
    const btn = target.closest<HTMLElement>("button");
    if (!btn || btn.hasAttribute("disabled")) return;

    const players = btn.dataset.costPlayers;
    if (players) {
      const n = Number(players);
      if (n === 2 || n === 3 || n === 4 || n === 5) {
        st.players = n;
        // 선택한 인원에 9홀 1회 요금이 없으면 18홀로 돌린다
        if (nineSelected(model, st) && model.nine[st.day] == null) st.holes = 18;
        draw();
      }
      return;
    }
    const basis = btn.dataset.costBasis;
    if (basis === "official" || basis === "market") {
      st.basis = basis;
      const pair = model.fees[basis];
      // 그 기준에 고른 요일이 없으면 있는 요일로 옮긴다(없는 요일로 계산하지 않는다)
      if (pair[st.day] == null) st.day = pair.weekday != null ? "weekday" : "weekend";
      // 관측 최저가는 홀수 조건이 섞인 최저가 — 9홀 1회 요금으로는 계산하지 않는다
      if (basis === "market" && st.holes === 9) {
        st.holes = model.feeHoles ?? 18;
        st.cart = st.cart && model.cart != null;
      }
      draw();
      return;
    }
    const day = btn.dataset.costDay;
    if (day === "weekday" || day === "weekend") {
      st.day = day;
      // 선택한 요일에 9홀 1회 요금이 없으면 18홀로 돌린다
      if (nineSelected(model, st) && model.nine[st.day] == null) {
        st.holes = 18;
        st.cart = model.cart != null;
      }
      draw();
      return;
    }
    const holes = btn.dataset.costHoles;
    if (holes != null && Number.isFinite(Number(holes))) {
      st.holes = Number(holes);
      // 홀수에 따라 카트 요금이 있는 곳이 다르다 — 없는 쪽으로 바꾸면 카트를 빼고 계산한다
      st.cart = (nineSelected(model, st) ? model.nine.cart : model.cart) != null;
      draw();
      return;
    }
    const opt = btn.dataset.costOpt;
    if (opt === "cart") {
      st.cart = !st.cart;
      draw();
      return;
    }
    if (opt === "caddie") {
      st.caddie = !st.caddie;
      draw();
      return;
    }

    const act = btn.dataset.costAct;
    if (act === "copy") {
      void shareOrCopy(settlementText(model, st)).then((how) => {
        announce(how === "failed" ? t("cost.copyFailed") : t("cost.copied"));
      });
      return;
    }
    if (act === "share") {
      void shareOrCopy(settlementText(model, st)).then((how) => {
        announce(
          how === "shared" ? t("cost.shared")
            : how === "copied" ? t("cost.shareCopied")
              : t("cost.shareFailed"),
        );
      });
    }
  });

  draw();
}

/** 데이터에서 계산기 모델을 만든다 — app.ts 가 요금·운영 규칙을 적용해 넘긴다 */
export function costModelFrom(parts: {
  id: string;
  name: string;
  /** 기준별 1인 요금 — 공식 요금표와 관측 최저가를 섞지 않고 그대로 받는다 */
  fees: Record<FeeBasisKey, DayFees>;
  /** 요금이 매겨진 라운드 홀수 — 없으면 18홀(표준 라운드), null 이면 홀수 기준 미확인 */
  feeHoles?: number | null;
  checkedAt?: Partial<Record<FeeBasisKey, string>>;
  cart: number | null;
  /** 카트비 청구 단위 — 없으면 미확인 */
  cartUnit?: CartUnit;
  cartNote: string;
  caddie: number | null;
  caddieNote: string;
  caddieNone: boolean;
  players: Record<PlayerCount, PlayerInfo>;
  greenDetail: string | null;
  cartDetail: string | null;
  note: string;
}): CostModel {
  const fees: Record<FeeBasisKey, DayFees> = {
    official: { weekday: parts.fees.official.weekday, weekend: parts.fees.official.weekend },
    market: { weekday: parts.fees.market.weekday, weekend: parts.fees.market.weekend },
  };
  return {
    id: parts.id,
    name: parts.name,
    fees,
    checkedAt: {
      official: parts.checkedAt?.official ?? "",
      market: parts.checkedAt?.market ?? "",
    },
    // 기본 기준: 공식 요금표가 하나라도 있으면 공식, 없으면 관측 최저가
    defaultBasis: hasFees(fees.official) || !hasFees(fees.market) ? "official" : "market",
    feeHoles: parts.feeHoles === undefined ? 18 : parts.feeHoles,
    cart: parts.cart,
    cartUnit: normalizeCartUnit(parts.cartUnit),
    cartNote: cleanNote(parts.cartNote),
    caddie: parts.caddie,
    caddieNote: cleanNote(parts.caddieNote),
    caddieNone: parts.caddieNone,
    players: parts.players,
    nine: parseNineHole(parts.greenDetail, parts.cartDetail),
    note: cleanNote(parts.note),
  };
}
