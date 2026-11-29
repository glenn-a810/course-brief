/**
 * H1. 라운드 총비용 계산기
 *
 * 상세 페이지 `01 요금 · 예약` 의 요금 카드 바로 아래에 붙는다.
 * 데이터 규칙을 그대로 상속한다:
 *  - 없는 값은 '미확인'이며 0원이 아니다. 계산에서 빼고, 뺐다는 사실을 화면에 적는다.
 *  - 카트·캐디는 팀(4인 1팀) 기준 1회 청구로 계산하고, 그 가정을 카드에 밝힌다.
 *  - 2·3·5인은 '4인 요금이 적용되는 곳'이 많아 계산값과 함께 원문을 병기한다.
 */
import { cleanNote, shareOrCopy, won } from "./text.js";
import { esc } from "./util.js";
import { icon } from "./icons.js";
import { t } from "./i18n.js";

export type PlayerCount = 2 | 3 | 4 | 5;
export type PlayerState = "yes" | "conditional" | "no" | "unknown";
export type CostDay = "weekday" | "weekend";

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

export interface CostModel {
  id: string;
  name: string;
  weekday: number | null;
  weekend: number | null;
  greenSource: "official" | "market" | null;
  cart: number | null;
  cartNote: string;
  caddie: number | null;
  caddieNote: string;
  caddieNone: boolean;
  asOf: string;
  players: Record<PlayerCount, PlayerInfo>;
  nine: NineHoleFees;
  note: string;
}

interface CostState {
  players: PlayerCount;
  day: CostDay;
  holes: 18 | 9;
  cart: boolean;
  caddie: boolean;
}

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

function greenUnit(model: CostModel, st: CostState): number | null {
  if (st.holes === 9) return model.nine[st.day];
  return st.day === "weekday" ? model.weekday : model.weekend;
}

function compute(model: CostModel, st: CostState): CostResult {
  const unitGreen = greenUnit(model, st);
  const green = unitGreen != null ? unitGreen * st.players : null;
  // 9홀 카트는 18홀 카트와 다른 요금이라, 따로 확인된 값이 없으면 미확인으로 둔다
  const cartPrice = st.holes === 9 ? model.nine.cart : model.cart;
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

  if (!st.cart) {
    lines.push({ label: t("cost.optCart"), detail: t("cost.notIncluded"), amount: 0, excluded: false });
  } else if (cartPrice == null) {
    excludedLabels.push(st.holes === 9 ? t("cost.cart9") : t("cost.optCart"));
    lines.push({ label: t("cost.optCart"), detail: t("common.unknown"), amount: null, excluded: true });
  } else {
    lines.push({ label: t("cost.optCart"), detail: t("cost.teamOnce"), amount: cartPrice, excluded: false });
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
  const day: CostDay = model.weekday != null ? "weekday" : "weekend";
  return {
    players: 4,
    day,
    holes: 18,
    cart: model.cart != null,
    caddie: model.caddie != null && !model.caddieNone,
  };
}

function dayLabel(day: CostDay): string {
  return day === "weekday" ? t("common.weekday") : t("common.weekend");
}

function sourceLabel(source: CostModel["greenSource"]): string {
  if (source === "official") return t("common.official");
  if (source === "market") return t("common.marketLong");
  return "";
}

/** 정산·공유에 쓰는 한 줄 요약 */
export function settlementText(model: CostModel, st: CostState): string {
  const r = compute(model, st);
  const opts: string[] = [];
  if (st.cart && r.cartPrice != null) opts.push(t("cost.optCart"));
  if (model.caddieNone) opts.push(t("fee.noCaddie"));
  else if (st.caddie && model.caddie != null) opts.push(t("cost.optCaddie"));
  const head = `${model.name} · ${t("cost.playersN", { n: st.players })} ${dayLabel(st.day)} ${t("filter.holesValue", { n: st.holes })}`;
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

function dayHTML(model: CostModel, st: CostState): string {
  const dayValue = (day: CostDay): number | null =>
    st.holes === 9 ? model.nine[day] : day === "weekday" ? model.weekday : model.weekend;
  // 확인된 요금이 있는 요일만 버튼으로 띄운다. 하나뿐이면 버튼 대신 고정 표시.
  const days = (["weekday", "weekend"] as CostDay[]).filter((d) => dayValue(d) != null);
  let dayRow = "";
  if (days.length === 1) {
    dayRow = fixedRow(t("cost.day"), dayLabel(days[0]), won(dayValue(days[0]) as number));
  } else if (days.length > 1) {
    const buttons = days.map((day) =>
      segButton(dayLabel(day), won(dayValue(day) as number), st.day === day, ` data-cost-day="${day}"`),
    ).join("");
    dayRow = `<div class="calc-row">
      <span class="calc-label">${esc(t("cost.day"))}</span>
      <div class="seg" role="group" aria-label="${esc(t("cost.dayAria"))}">${buttons}</div>
    </div>`;
  }
  // 9홀 요금이 확인된 구장에서만 9홀 버튼을 낸다. 18홀 하나뿐이면 고정 표시.
  const nineOk = model.nine[st.day] != null;
  const holesRow = nineOk
    ? `<div class="calc-row">
      <span class="calc-label">${esc(t("cost.holes"))}</span>
      <div class="seg" role="group" aria-label="${esc(t("cost.holesAria"))}">${
        ([18, 9] as Array<18 | 9>).map((h) =>
          segButton(t("filter.holesValue", { n: h }), "", st.holes === h, ` data-cost-holes="${h}"`),
        ).join("")
      }</div>
    </div>`
    : fixedRow(t("cost.holes"), t("filter.holesValue", { n: 18 }));
  return dayRow + holesRow;
}

function optionsHTML(model: CostModel, st: CostState): string {
  // 요금이 확인된 옵션만 토글로 낸다 — '미확인' 달린 토글은 눌러도 합계가 달라지지 않아 소음만 된다.
  // 빠진 항목은 합계 아래 안내 문구(cost.noteNoCart·cost.noteNoCaddie·cost.note9)가 설명한다.
  const cartPrice = st.holes === 9 ? model.nine.cart : model.cart;
  const opt = (key: "cart" | "caddie", label: string, value: string, on: boolean, disabled: boolean): string =>
    `<button type="button" class="opt${on ? " is-on" : ""}" data-cost-opt="${key}" aria-pressed="${on}"${
      disabled ? " disabled" : ""
    }>
      <span class="opt-check" aria-hidden="true">${icon("check")}</span>
      <span class="opt-label">${esc(label)}</span>
      <span class="opt-value">${esc(value)}</span>
    </button>`;
  const rows: string[] = [];
  if (cartPrice != null) {
    rows.push(opt("cart", t("cost.optCart"), t("cost.perTeamValue", { n: won(cartPrice) }), st.cart, false));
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
  if (st.holes === 9 && model.nine.cart == null) {
    notes.push(t("cost.note9"));
  }
  if (model.cart == null && st.holes === 18) {
    notes.push(t("cost.noteNoCart"));
  }
  if (model.caddie == null && !model.caddieNone) {
    notes.push(t("cost.noteNoCaddie"));
  }
  if (model.note) notes.push(model.note);
  notes.push(t("cost.noteTax"));
  const srcLabel = sourceLabel(model.greenSource);
  const src = srcLabel
    ? `<p class="calc-src">${esc(t("cost.srcLine", { src: srcLabel }))}${model.asOf ? esc(t("cost.srcChecked", { date: model.asOf })) : ""}</p>`
    : "";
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
        // 선택한 인원에 9홀 요금이 없으면 18홀로 돌린다
        if (st.holes === 9 && model.nine[st.day] == null) st.holes = 18;
        draw();
      }
      return;
    }
    const day = btn.dataset.costDay;
    if (day === "weekday" || day === "weekend") {
      st.day = day;
      // 선택한 요일에 9홀 요금이 없으면 18홀로 돌린다
      if (st.holes === 9 && model.nine[st.day] == null) {
        st.holes = 18;
        st.cart = model.cart != null;
      }
      draw();
      return;
    }
    const holes = btn.dataset.costHoles;
    if (holes === "18" || holes === "9") {
      st.holes = Number(holes) === 9 ? 9 : 18;
      // 홀수에 따라 카트 요금이 있는 곳이 다르다 — 없는 쪽으로 바꾸면 카트를 빼고 계산한다
      st.cart = (st.holes === 9 ? model.nine.cart : model.cart) != null;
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
  weekday: number | null;
  weekend: number | null;
  greenSource: "official" | "market" | null;
  cart: number | null;
  cartNote: string;
  caddie: number | null;
  caddieNote: string;
  caddieNone: boolean;
  asOf: string;
  players: Record<PlayerCount, PlayerInfo>;
  greenDetail: string | null;
  cartDetail: string | null;
  note: string;
}): CostModel {
  return {
    id: parts.id,
    name: parts.name,
    weekday: parts.weekday,
    weekend: parts.weekend,
    greenSource: parts.greenSource,
    cart: parts.cart,
    cartNote: cleanNote(parts.cartNote),
    caddie: parts.caddie,
    caddieNote: cleanNote(parts.caddieNote),
    caddieNone: parts.caddieNone,
    asOf: parts.asOf,
    players: parts.players,
    nine: parseNineHole(parts.greenDetail, parts.cartDetail),
    note: cleanNote(parts.note),
  };
}
