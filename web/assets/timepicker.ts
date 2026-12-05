/**
 * 시간 선택기 — 브라우저 기본 `<input type="time">` 을 대신하는 서비스 스타일 시·분 그리드.
 *
 * 왜 직접 그리는가
 *  - `<input type="time">` 은 OS·브라우저가 자기 휠(Windows 크롬은 회색 사각 팝업)을 띄우고,
 *    분 간격·색·모서리·글꼴을 서비스 토큰으로 맞출 수 없다. 티업 시간처럼 5분 단위로
 *    훑어보며 고르는 값에는 휠보다 그리드가 빠르다.
 *  - 바로 옆 날짜 필드(`datepicker.ts`)와 같은 높이·테두리·모서리·그림자로 맞춘다.
 *
 * 쓰는 법
 *  - 카드 HTML 안에는 빈 자리(`<span data-prep-timefield></span>`)만 두고, 그린 뒤 `mountTimeField` 로 붙인다.
 *  - 팝오버는 `position: fixed` 로 body 에 붙인다 — 카드의 overflow·transform 에 잘리지 않게.
 *  - 화면이 다시 그려져 자리가 사라지면 팝오버도 같이 닫는다(새로 붙일 때 이전 것을 닫는다).
 *
 * 값의 생김새
 *  - 저장·전달하는 값은 `HH:MM` 24시간(`07:30`) — 준비 카드의 일정 표시·ICS 와 같은 형식이다.
 *  - 미선택은 빈 문자열(``"``)이고, 필드에는 '시간 선택'이 회색으로 보인다.
 */
import { esc } from "./util.js";
import { icon } from "./icons.js";
import { t } from "./i18n.js";

export interface TimeFieldOptions {
  /** HH:MM (24시간) — 빈 문자열이면 미선택 */
  value: string;
  /** 고른 시각이 바뀌면 부른다 — 지우기는 빈 문자열 */
  onChange: (value: string) => void;
  /** 스크린리더용 이름(없으면 '시간 선택') */
  label?: string;
  /** 분 그리드 간격(분). 기본 5분 */
  step?: number;
  /** 값이 없을 때 팝오버가 열리는 시각(기본 07:30) — 바로 '완료'를 누르면 이 값이 된다 */
  fallback?: string;
}

interface OpenPicker {
  close: () => void;
}

let current: OpenPicker | null = null;
let seq = 0;

/** 열려 있는 시간 선택기를 닫는다 — 화면을 다시 그리기 전에 부른다. */
export function closeTimePicker(): void {
  current?.close();
}

function pad2(n: number): string {
  return String(n).padStart(2, "0");
}

/** `07:30` → { h: 7, m: 30 } — 형식이 아니면 null */
function parseHM(value: string): { h: number; m: number } | null {
  const m = /^(\d{1,2}):(\d{2})$/.exec((value ?? "").trim());
  if (!m) return null;
  const h = Number(m[1]);
  const min = Number(m[2]);
  if (!Number.isInteger(h) || h < 0 || h > 23) return null;
  if (!Number.isInteger(min) || min < 0 || min > 59) return null;
  return { h, m: min };
}

function hmText(h: number, m: number): string {
  return `${pad2(h)}:${pad2(m)}`;
}

/** 필드에 보이는 값 — 고른 시각(`07:30`) 또는 '시간 선택' */
export function timeFieldText(value: string): string {
  const v = parseHM(value);
  return v ? hmText(v.h, v.m) : t("tp.pick");
}

/* 한 번만 거는 문서 수준 정리 — 다른 곳을 누르거나 화면이 바뀌면 닫는다 */
let wired = false;
function wireOnce(): void {
  if (wired) return;
  wired = true;
  document.addEventListener("pointerdown", (ev) => {
    if (!current) return;
    const el = ev.target;
    if (!(el instanceof Node)) return;
    const pop = document.querySelector(".timepop");
    if (pop?.contains(el)) return;
    if (el instanceof Element && el.closest("[data-plan-timefield], [data-prep-timefield]")) return;
    current.close();
  }, true);
  window.addEventListener("hashchange", () => current?.close());
}

/**
 * 카드 안의 빈 자리에 시간 필드를 붙인다. 이미 열려 있는 시간 선택기는 닫는다.
 */
export function mountTimeField(host: HTMLElement, opts: TimeFieldOptions): void {
  closeTimePicker();
  wireOnce();

  const step = opts.step && Number.isFinite(opts.step) && opts.step > 0 ? Math.min(30, Math.round(opts.step)) : 5;
  const fallback = parseHM(opts.fallback ?? "07:30") ?? { h: 7, m: 30 };
  const start = parseHM(opts.value) ?? fallback;
  const uid = `tp${++seq}`;
  /** 지금 팝오버에 보이는(아직 저장하지 않은) 시각 */
  let hour = start.h;
  let minute = start.m;
  /** 다시 그린 뒤에 되돌려 줄 포커스 — `h:9` / `m:30` */
  let focusKey = "";

  const empty = !parseHM(opts.value);
  host.innerHTML = `<button type="button" class="timefield" aria-haspopup="dialog" aria-expanded="false">
    <span class="timefield-text${empty ? " is-empty" : ""}">${esc(timeFieldText(opts.value))}</span>${icon("clock", "timefield-ic")}
  </button>`;
  const trigger = host.querySelector<HTMLButtonElement>(".timefield");
  if (!trigger) return;
  // 보이는 라벨(티업 시간)과 값을 스크린리더에도 함께 읽어 준다
  if (opts.label) trigger.setAttribute("aria-label", `${opts.label}, ${timeFieldText(opts.value)}`);

  const pop = document.createElement("div");
  pop.className = "timepop";
  pop.setAttribute("role", "dialog");
  pop.setAttribute("aria-modal", "false");
  pop.setAttribute("aria-label", opts.label ?? t("tp.title"));
  pop.hidden = true;
  // body 에는 열 때만 붙인다 — 화면을 다시 그려 자리가 사라져도 빈 팝오버가 남지 않는다

  /** 이 필드의 선택기가 살아 있는 동안만 true — 화면을 다시 그려 자리가 사라진 뒤의 호출은 무시한다 */
  let live = false;
  const close = (focusBack = false): void => {
    if (!live) return;
    live = false;
    listen(false);
    pop.hidden = true;
    pop.remove();
    trigger.setAttribute("aria-expanded", "false");
    if (current?.close === closeRef) current = null;
    if (host.isConnected) host.removeAttribute("data-open");
    if (focusBack && trigger.isConnected) trigger.focus({ preventScroll: true });
  };
  const closeRef = (): void => close();

  /** 보여 줄 분 목록 — 5분 간격에, 지금 값이 간격 밖이면(예: 07:04) 그 분도 넣는다 */
  const minutes = (): number[] => {
    const out: number[] = [];
    for (let m = 0; m < 60; m += step) out.push(m);
    if (!out.includes(minute)) out.push(minute);
    return out.sort((a, b) => a - b);
  };

  /** 달력이 화면 밖으로 밀려나지 않게 다시 그리는 동안에는 focusout 으로 닫지 않는다 */
  let drewAt = 0;

  const draw = (focus = focusKey): void => {
    const hours = Array.from({ length: 24 }, (_, h) => h);
    const mins = minutes();
    const cell = (kind: "h" | "m", value: number, on: boolean): string =>
      `<button type="button" class="timepop-cell${on ? " is-on" : ""}" data-tp-${kind}="${value}" aria-pressed="${on}">${pad2(value)}</button>`;
    pop.innerHTML = `<div class="timepop-head">
        <span class="timepop-cap">${esc(opts.label ?? t("tp.title"))}</span>
        <span class="timepop-val" aria-live="polite">${esc(hmText(hour, minute))}</span>
        <span class="timepop-stepwrap">
          <button type="button" class="timepop-step" data-tp-delta="-1" aria-label="${esc(t("tp.earlier"))}">−</button>
          <button type="button" class="timepop-step" data-tp-delta="1" aria-label="${esc(t("tp.later"))}">+</button>
        </span>
      </div>
      <p class="timepop-legend" id="${uid}-h">${esc(t("tp.hour"))}</p>
      <div class="timepop-grid" role="group" aria-labelledby="${uid}-h">${hours.map((h) => cell("h", h, h === hour)).join("")}</div>
      <p class="timepop-legend" id="${uid}-m">${esc(t("tp.minute"))}</p>
      <div class="timepop-grid timepop-grid-min" role="group" aria-labelledby="${uid}-m">${mins.map((m) => cell("m", m, m === minute)).join("")}</div>
      <div class="timepop-foot">
        <button type="button" class="timepop-clear" data-tp-clear>${esc(t("tp.clear"))}</button>
        <button type="button" class="timepop-done" data-tp-done>${esc(t("tp.done"))}</button>
      </div>`;
    if (focus) {
      const [kind, value] = focus.split(":");
      pop.querySelector<HTMLElement>(`[data-tp-${kind}="${value}"]`)?.focus({ preventScroll: true });
    }
    drewAt = Date.now();
  };

  const place = (): void => {
    const b = trigger.getBoundingClientRect();
    const pad = 10;
    const gap = 8;
    // 높이를 먼저 재고, 들어가는 쪽(아래/위)을 고른다
    pop.style.maxHeight = "";
    const w = pop.offsetWidth;
    const h = pop.offsetHeight;
    const left = Math.min(Math.max(pad, b.left), Math.max(pad, window.innerWidth - w - pad));
    const below = window.innerHeight - b.bottom - gap - pad;
    const above = b.top - gap - pad;
    let top: number;
    if (h <= below) {
      top = b.bottom + gap;
    } else if (h <= above) {
      top = b.top - gap - h;
    } else if (below >= above) {
      // 어느 쪽도 다 들어가지 않으면 넓은 쪽에 붙이고 안에서 스크롤한다 — 입력칸은 덮지 않는다
      pop.style.maxHeight = `${Math.max(180, Math.floor(below))}px`;
      top = b.bottom + gap;
    } else {
      const cap = Math.max(180, Math.floor(above));
      pop.style.maxHeight = `${cap}px`;
      top = Math.max(pad, b.top - gap - Math.min(h, cap));
    }
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;
  };

  const open = (): void => {
    if (current) current.close();
    live = true;
    listen(true);
    current = { close: closeRef };
    const cur = parseHM(opts.value) ?? fallback;
    hour = cur.h;
    minute = cur.m;
    focusKey = `h:${hour}`;
    pop.hidden = false;
    if (!pop.isConnected) document.body.append(pop);
    host.setAttribute("data-open", "");
    trigger.setAttribute("aria-expanded", "true");
    draw();
    place();
  };

  /** ±1분 — 자정을 넘으면 하루 안에서 감싼다(23:59 + 1 → 00:00) */
  const shift = (by: number): void => {
    const total = ((hour * 60 + minute + by) % 1440 + 1440) % 1440;
    hour = Math.floor(total / 60);
    minute = total % 60;
  };

  /** 고른 값을 저장하고 닫는다 — 화면 갱신은 부른 쪽(prep)이 한다 */
  const commit = (value: string): void => {
    opts.onChange(value);
    close();
  };

  trigger.addEventListener("click", (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    if (pop.hidden) open();
    else close(true);
  });

  pop.addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;
    ev.preventDefault();
    const hBtn = target.closest<HTMLElement>("[data-tp-h]");
    if (hBtn) {
      hour = Number(hBtn.dataset.tpH ?? hour);
      focusKey = `h:${hour}`;
      draw(focusKey);
      return;
    }
    const mBtn = target.closest<HTMLElement>("[data-tp-m]");
    if (mBtn) {
      minute = Number(mBtn.dataset.tpM ?? minute);
      focusKey = `m:${minute}`;
      draw(focusKey);
      return;
    }
    const delta = target.closest<HTMLElement>("[data-tp-delta]");
    if (delta) {
      shift(Number(delta.dataset.tpDelta ?? "0"));
      draw(focusKey);
      return;
    }
    if (target.closest("[data-tp-clear]")) {
      commit("");
      return;
    }
    if (target.closest("[data-tp-done]")) commit(hmText(hour, minute));
  });

  /* 키보드 — 화살표로 칸을 옮기고, Enter·Space 로 고르고, Esc 로 닫는다 */
  pop.addEventListener("keydown", (ev) => {
    const key = ev.key;
    if (key === "Escape") {
      ev.preventDefault();
      close(true);
      return;
    }
    const cell = ev.target instanceof Element ? ev.target.closest<HTMLElement>("[data-tp-h], [data-tp-m]") : null;
    if (!cell) return;
    const isHour = cell.hasAttribute("data-tp-h");
    const list = Array.from(pop.querySelectorAll<HTMLElement>(isHour ? "[data-tp-h]" : "[data-tp-m]"));
    const index = list.indexOf(cell);
    if (index < 0) return;
    const cols = 6;
    let next = -1;
    if (key === "ArrowRight") next = index + 1;
    else if (key === "ArrowLeft") next = index - 1;
    else if (key === "ArrowDown") next = index + cols;
    else if (key === "ArrowUp") next = index - cols;
    else return;
    if (next < 0 || next >= list.length) return;
    ev.preventDefault();
    const to = list[next];
    focusKey = isHour ? `h:${to.dataset.tpH}` : `m:${to.dataset.tpM}`;
    to.focus({ preventScroll: true });
  });

  pop.addEventListener("focusout", () => {
    // 버튼을 지우고 다시 그리면 포커스가 잠깐 body 로 떨어지는데, 그때는 닫지 않는다
    setTimeout(() => {
      if (!live) return;
      const a = document.activeElement;
      if (a instanceof Node && pop.contains(a)) return;
      if (Date.now() - drewAt < 250) return;
      close();
    }, 0);
  });

  /* 화면이 스크롤·확대되면 선택기를 입력칸에 다시 붙인다(입력칸이 화면 밖이면 닫는다) */
  const onViewport = (): void => {
    if (!live) return;
    const b = trigger.getBoundingClientRect();
    if (b.bottom < 0 || b.top > window.innerHeight) { close(); return; }
    place();
  };
  let listening = false;
  const listen = (on: boolean): void => {
    if (on === listening) return;
    listening = on;
    if (on) {
      window.addEventListener("scroll", onViewport, { capture: true, passive: true });
      window.addEventListener("resize", onViewport, { passive: true });
    } else {
      window.removeEventListener("scroll", onViewport, { capture: true } as EventListenerOptions);
      window.removeEventListener("resize", onViewport);
    }
  };
}
