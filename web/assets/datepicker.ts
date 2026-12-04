/**
 * 날짜 선택기 — 브라우저 기본 `<input type="date">` 팝업을 대신하는 서비스 스타일 달력.
 *
 * 왜 직접 그리는가
 *  - `<input type="date">` 를 누르면 OS·브라우저가 자기 달력(Windows 크롬은 흰 사각 팝업)을 띄운다.
 *    색·모서리·글꼴을 서비스 토큰으로 맞출 수 없고, 좁은 화면에서는 아래 카드 글자와 겹친다.
 *    (2026-12-05 제보: 라운드 플래너·라운드 준비 카드의 날짜 입력)
 *  - 값의 생김새도 OS 마다 달라(`2026. 12. 04.`) 옆의 요일·기준 표기와 리듬이 어긋났다.
 *
 * 쓰는 법
 *  - 카드 HTML 안에는 빈 자리(`<span data-datefield></span>`)만 두고, 그린 뒤에 `mountDateField` 로 붙인다.
 *  - 팝오버는 `position: fixed` 로 body 에 붙인다 — 카드의 overflow·transform 에 잘리지 않게.
 *  - 화면이 다시 그려져 자리가 사라지면 팝오버도 같이 닫는다(새로 붙일 때 이전 것을 닫는다).
 */
import { esc } from "./util.js";
import { icon } from "./icons.js";
import { addDays, fmtDay, isoOf, parseISO, today, weekdayName } from "./rules.js";
import { getLang, t } from "./i18n.js";

export interface DateFieldOptions {
  /** YYYY-MM-DD */
  value: string;
  /** 이 날 이전은 고를 수 없다(YYYY-MM-DD) */
  min?: string;
  /** 이 날 이후는 고를 수 없다(YYYY-MM-DD) */
  max?: string;
  /** 고른 날짜가 바뀌면 부른다 */
  onChange: (iso: string) => void;
  /** 스크린리더용 이름(없으면 '날짜') */
  label?: string;
}

interface OpenPicker {
  close: () => void;
}

let current: OpenPicker | null = null;

/** 열려 있는 달력을 닫는다 — 화면을 다시 그리기 전에 부른다. */
export function closeDatePicker(): void {
  current?.close();
}

function locale(): string {
  const lang = getLang();
  return lang === "en" ? "en-US" : lang === "ja" ? "ja-JP" : "ko-KR";
}

/** 필드에 보이는 값 — `2026. 12. 04. (금)` */
export function dateFieldText(iso: string): string {
  const d = parseISO(iso);
  if (!d) return t("dp.pick");
  const p = (n: number): string => String(n).padStart(2, "0");
  return `${d.getFullYear()}. ${p(d.getMonth() + 1)}. ${p(d.getDate())}. (${weekdayName(d)})`;
}

/** 월 이름 — 2026년 12월 / December 2026 / 2026年12月 */
function monthLabel(d: Date): string {
  return new Intl.DateTimeFormat(locale(), { year: "numeric", month: "long" }).format(d);
}

/** 달력 머리글의 요일 한 글자 — 일 월 화 수 목 금 토 */
function narrowWeekdays(): string[] {
  const fmt = new Intl.DateTimeFormat(locale(), { weekday: "narrow" });
  return Array.from({ length: 7 }, (_, i) => fmt.format(new Date(2026, 0, 4 + i)));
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
    const pop = document.querySelector(".datepop");
    if (pop?.contains(el)) return;
    if (el instanceof Element && el.closest("[data-plan-datefield], [data-prep-datefield]")) return;
    current.close();
  }, true);
  window.addEventListener("hashchange", () => current?.close());
}

/**
 * 카드 안의 빈 자리에 날짜 필드를 붙인다. 이미 열려 있는 달력은 닫는다.
 */
export function mountDateField(host: HTMLElement, opts: DateFieldOptions): void {
  closeDatePicker();
  wireOnce();

  const selected = parseISO(opts.value) ?? today();
  const minIso = opts.min ?? "";
  const maxIso = opts.max ?? "";
  const minTime = parseISO(minIso)?.getTime() ?? -Infinity;
  const maxTime = parseISO(maxIso)?.getTime() ?? Infinity;
  /** 달력에 보이는 달 — 고른 날짜가 있는 달에서 시작한다 */
  let view = new Date(selected.getFullYear(), selected.getMonth(), 1, 12);

  host.innerHTML = `<button type="button" class="datefield" aria-haspopup="dialog" aria-expanded="false">
    <span class="datefield-text">${esc(dateFieldText(opts.value))}</span>${icon("calendar", "datefield-ic")}
  </button>`;
  const trigger = host.querySelector<HTMLButtonElement>(".datefield");
  if (!trigger) return;
  // 보이는 라벨(라운드 예정일·라운드 날짜)과 값을 스크린리더에도 함께 읽어 준다
  if (opts.label) trigger.setAttribute("aria-label", `${opts.label}, ${dateFieldText(opts.value)}`);

  const pop = document.createElement("div");
  pop.className = "datepop";
  pop.setAttribute("role", "dialog");
  pop.setAttribute("aria-modal", "false");
  pop.setAttribute("aria-label", opts.label ?? t("dp.title"));
  pop.hidden = true;
  // body 에는 열 때만 붙인다 — 화면을 다시 그려 자리가 사라져도 빈 팝오버가 남지 않는다

  /** 이 필드의 달력이 살아 있는 동안만 true — 화면을 다시 그려 자리가 사라진 뒤의 호출은 무시한다 */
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
  // current 에는 같은 close 를 감싼 객체를 넣어 두므로, 자기 것인지 비교할 때 이 참조를 쓴다
  const closeRef = (): void => close();

  const disabled = (d: Date): boolean => d.getTime() < minTime || d.getTime() > maxTime;

  /** 달력이 화면 밖으로 밀려나지 않게 다시 그리는 동안에는 focusout 으로 닫지 않는다 */
  let drewAt = 0;

  const draw = (): void => {
    const wd = narrowWeekdays();
    const first = new Date(view.getFullYear(), view.getMonth(), 1, 12);
    const start = addDays(first, -first.getDay()); // 일요일 시작
    const cells: string[] = [];
    for (let i = 0; i < 42; i++) {
      const d = addDays(start, i);
      const iso = isoOf(d);
      const out = d.getMonth() !== view.getMonth();
      const on = iso === opts.value;
      const isToday = iso === isoOf(today());
      const off = disabled(d);
      const cls = ["datepop-day"];
      if (out) cls.push("is-out");
      if (on) cls.push("is-on");
      if (isToday) cls.push("is-today");
      if (off) cls.push("is-off");
      cells.push(`<button type="button" class="${cls.join(" ")}" data-dp-day="${iso}"
        ${off ? "disabled" : ""} aria-pressed="${on}"${on ? ' aria-current="date"' : ""}
        aria-label="${esc(fmtDay(d))}"><span>${d.getDate()}</span></button>`);
    }
    // 이번 달에 속한 날이 6주를 다 채우지 않으면 마지막 줄을 덜 그린다(여백 최소화)
    const lastRow = cells.slice(35).some((c) => !c.includes("is-out"));
    const rows = lastRow ? cells : cells.slice(0, 35);
    pop.innerHTML = `<div class="datepop-head">
        <button type="button" class="datepop-nav" data-dp-nav="-1" aria-label="${esc(t("dp.prev"))}">${icon("chevron", "to-prev")}</button>
        <span class="datepop-month" aria-live="polite">${esc(monthLabel(view))}</span>
        <button type="button" class="datepop-nav" data-dp-nav="1" aria-label="${esc(t("dp.next"))}">${icon("chevron", "to-next")}</button>
      </div>
      <div class="datepop-week" aria-hidden="true">${wd.map((w) => `<span>${esc(w)}</span>`).join("")}</div>
      <div class="datepop-grid">${rows.join("")}</div>
      <div class="datepop-foot">
        <button type="button" class="datepop-today" data-dp-today ${disabled(today()) ? "disabled" : ""}>${esc(t("dp.today"))}</button>
      </div>`;
    const onBtn = pop.querySelector<HTMLElement>(".datepop-day.is-on") ?? pop.querySelector<HTMLElement>(".datepop-day:not(.is-off)");
    onBtn?.focus({ preventScroll: true });
    drewAt = Date.now();
  };

  const place = (): void => {
    const b = trigger.getBoundingClientRect();
    const w = pop.offsetWidth;
    const h = pop.offsetHeight;
    const pad = 10;
    let left = Math.min(Math.max(pad, b.left), Math.max(pad, window.innerWidth - w - pad));
    let top = b.bottom + 8;
    if (top + h > window.innerHeight - pad) {
      const above = b.top - h - 8;
      top = above >= pad ? above : Math.max(pad, window.innerHeight - h - pad);
    }
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;
  };

  const open = (): void => {
    if (current) current.close();
    live = true;
    listen(true);
    current = { close: closeRef };
    pop.hidden = false;
    if (!pop.isConnected) document.body.append(pop);
    host.setAttribute("data-open", "");
    trigger.setAttribute("aria-expanded", "true");
    view = new Date(selected.getFullYear(), selected.getMonth(), 1, 12);
    draw();
    place();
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
    const nav = target.closest<HTMLElement>("[data-dp-nav]");
    if (nav) {
      const by = Number(nav.dataset.dpNav ?? "0");
      view = new Date(view.getFullYear(), view.getMonth() + by, 1, 12);
      draw();
      place();
      return;
    }
    if (target.closest("[data-dp-today]")) {
      const iso = isoOf(today());
      if (!disabled(today())) {
        opts.onChange(iso);
        close();
      }
      return;
    }
    const day = target.closest<HTMLButtonElement>("[data-dp-day]");
    if (day && !day.disabled) {
      const iso = day.dataset.dpDay ?? "";
      if (iso) {
        opts.onChange(iso);
        close();
      }
    }
  });

  /* 키보드 — 화살표로 하루/일주일, PageUp·PageDown 으로 달, Enter 로 선택, Esc 로 닫기 */
  pop.addEventListener("keydown", (ev) => {
    const key = ev.key;
    if (key === "Escape") {
      ev.preventDefault();
      close(true);
      return;
    }
    const focusIso = (pop.querySelector<HTMLElement>(".datepop-day:focus")?.dataset.dpDay) ?? opts.value;
    const base = parseISO(focusIso) ?? today();
    const step = (days: number): void => {
      ev.preventDefault();
      const next = addDays(base, days);
      if (next.getMonth() !== view.getMonth() || next.getFullYear() !== view.getFullYear()) {
        view = new Date(next.getFullYear(), next.getMonth(), 1, 12);
        draw();
        place();
        pop.querySelector<HTMLElement>(`[data-dp-day="${isoOf(next)}"]`)?.focus({ preventScroll: true });
        return;
      }
      pop.querySelector<HTMLElement>(`[data-dp-day="${isoOf(next)}"]`)?.focus({ preventScroll: true });
    };
    if (key === "ArrowLeft") step(-1);
    else if (key === "ArrowRight") step(1);
    else if (key === "ArrowUp") step(-7);
    else if (key === "ArrowDown") step(7);
    else if (key === "PageUp" || key === "PageDown") {
      ev.preventDefault();
      const by = key === "PageUp" ? -1 : 1;
      view = new Date(view.getFullYear(), view.getMonth() + by, 1, 12);
      draw();
      place();
    }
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

  /* 화면이 스크롤·확대되면 달력을 입력칸에 다시 붙인다(입력칸이 화면 밖이면 닫는다) */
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
