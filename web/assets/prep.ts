/**
 * M5 — 라운드 준비 카드 (전날 요약·인쇄)
 *
 * 상세의 7개 영역에 흩어진 "라운드 당일 확인 항목"만 모아 한 장으로 만든다.
 *  - 확인된 값만 적고, 값이 없으면 줄을 만들지 않는다("미확인"을 "없음"으로 바꾸지 않는다).
 *  - 날짜를 바꾸면 취소 마감(H2)과 날씨(M1)가 함께 다시 계산된다.
 *  - 인쇄는 브라우저 인쇄(@media print)로 처리한다 — 별도 PDF 생성 없이 종이·PDF 모두 가능.
 */
import type { ParsedCancel } from "../../shared/types";
import { esc } from "./util.js";
import { icon } from "./icons.js";
import {
  addDays,
  buildIcs,
  daysBetween,
  dayTypeOf,
  downloadIcs,
  fmtDay,
  freeDeadline,
  isoOf,
  parseISO,
  today,
  weekdayName,
} from "./rules.js";
import { loadWeather, suitability, weatherFor } from "./weather.js";
import type { DailyWeather } from "./weather.js";
import { copyText, courseUrl } from "./text.js";
import { closeDatePicker, mountDateField } from "./datepicker.js";
import { closeTimePicker, mountTimeField } from "./timepicker.js";
import { money, t } from "./i18n.js";
import { cartCost, normalizeCartUnit, teamTotal } from "../../shared/pricing.js";
import type { CartUnit } from "../../shared/pricing.js";

export interface PrepFact {
  label: string;
  value: string;
  /** 값 앞에 붙는 상태 배지 — 라벨과 값 사이의 읽는 축이 다른 항목(티샷 매트)만 쓴다 */
  badge?: { label: string; tone: "ok" | "warn" | "danger" | "info" };
}

export interface PrepModel {
  id: string;
  name: string;
  region: string;
  address: string;
  ic: string;
  tel: string;
  homepage: string;
  lat: number | null;
  lng: number | null;
  weekdayFee: number | null;
  weekendFee: number | null;
  /** 요금이 매겨진 라운드 홀수 — 없으면 18홀(표준 라운드), null 이면 홀수 기준 미확인 */
  feeHoles: number | null;
  cart: number | null;
  /** 카트비 청구 단위 — 1인당·팀당·그린피 포함·미확인 */
  cartUnit: CartUnit;
  caddie: number | null;
  caddieNone: boolean;
  asOf: string;
  cancel: ParsedCancel | null;
  cancelRaw: string;
  weatherSummary: string[];
  ops: PrepFact[];
  facilities: PrepFact[];
  rental: string;
  note: string;
  updated: string;
}

function nextSaturday(): string {
  const base = today();
  const diff = (6 - base.getDay() + 7) % 7;
  return isoOf(addDays(base, diff === 0 ? 7 : diff));
}

function factsHTML(facts: PrepFact[]): string {
  if (!facts.length) return "";
  return `<dl class="prep-facts">${facts.map((f) => `<div><dt>${esc(f.label)}</dt><dd>${
    f.badge ? `<span class="prep-tag tone-${f.badge.tone}">${esc(f.badge.label)}</span>` : ""
  }${esc(f.value)}</dd></div>`).join("")}</dl>`;
}

function costHTML(model: PrepModel, day: "weekday" | "weekend"): string {
  const green = day === "weekend" ? model.weekendFee : model.weekdayFee;
  // 기준 홀수를 모르는 구장은 홀수를 쓰지 않는다 — 9홀 요금을 18홀로 적지 않기 위해
  const noteText = model.feeHoles == null
    ? t("prep.costNoteUnknown")
    : t("prep.costNote", { holes: model.feeHoles });
  const unit = normalizeCartUnit(model.cartUnit);
  if (green == null && model.cart == null && model.caddie == null && unit !== "included") return `<p class="prep-empty">${esc(t("prep.costEmpty"))}</p>`;
  const greenTotal = green != null ? green * 4 : null;
  // 계산기·목록 총액 정렬·비교표와 같은 함수로 합산한다 — 카트비 단위 반영
  const tt = teamTotal({
    greenPerPerson: green,
    players: 4,
    cart: model.cart,
    cartUnit: unit,
    caddie: model.caddie,
    caddieNone: model.caddieNone,
  });
  const total = tt.total;
  const cartLabel = unit === "per_person" ? t("prep.costCartPerson")
    : unit === "included" ? t("prep.costCartIncluded")
      : t("prep.costCart");
  const cartValue = unit === "included" ? t("common.includedGreen")
    : model.cart != null
      ? (unit === "per_person"
        ? `${money(model.cart)} × 4 = ${money(cartCost(model.cart, unit, 4) ?? 0)}`
        : unit === "unknown" ? `${money(model.cart)} (${t("common.unitUnknown")})` : money(model.cart))
      : t("fee.askCourse");
  const missing = [
    tt.cartMissing ? t("prep.costCart") : "",
    tt.cartUnitUnknown ? `${t("prep.costCart")} ${t("common.unitUnknown")}` : "",
    tt.caddieMissing && !model.caddieNone ? t("prep.costCaddie") : "",
  ].filter(Boolean);
  const row = (label: string, value: string, cls = ""): string => `<div class="prep-cost-row${cls}"><span>${esc(label)}</span><b>${esc(value)}</b></div>`;
  return `<div class="prep-cost">
    ${row(t("prep.costGreen4"), greenTotal != null ? money(greenTotal) : t("fee.askCourse"))}
    ${row(cartLabel, cartValue)}
    ${row(t("prep.costCaddie"), model.caddieNone ? t("fee.noCaddie") : model.caddie != null ? money(model.caddie) : t("fee.askCourse"))}
    ${row(t("prep.costTotal"), total != null ? money(total) : t("prep.costTotalNeed"), " is-total")}
    ${total != null ? row(t("prep.costPer"), money(Math.round(total / 4)), " is-sub") : ""}
  </div>
  ${missing.length ? `<p class="prep-note">${esc(t("prep.costMissing", { labels: missing.join("·") }))}</p>` : ""}
  <p class="prep-note">${esc(model.asOf ? t("prep.costNoteAsOf", { note: noteText, date: model.asOf }) : noteText)}</p>`;
}

export function renderPrep(root: HTMLElement, model: PrepModel, initialDate?: string): void {
  const state = { date: initialDate && parseISO(initialDate) ? initialDate : nextSaturday(), tee: "" };
  let weather: DailyWeather[] | null = null;
  let loading = true;

  const draw = (): void => {
    closeDatePicker();
    closeTimePicker();
    const round = parseISO(state.date) ?? today();
    const day = dayTypeOf(round);
    const dl = model.cancel ? freeDeadline(model.cancel, day, round) : null;
    const penaltyList = model.cancel?.penalty?.length
      ? model.cancel.penalty
        .slice(0, 2)
        .map((p) => `D-${Math.max(p.from_days, p.to_days)}${p.pct != null ? ` ${p.pct}%` : ""}${p.suspend_months ? t("prep.suspend", { n: p.suspend_months }) : ""}`)
        .join(", ")
      : "";
    const penaltyHint = penaltyList ? t("prep.penaltyHint", { list: penaltyList }) : "";
    const deadlineText = dl
      ? `${fmtDay(dl.date)}${dl.time ? ` ${dl.time}` : ` ${t("prep.deadlineUnknownTime")}`} · ${dl.passed ? t("plan.passed") : `D-${daysBetween(today(), dl.date)}`.replace("D-0", t("common.today"))}`
      : penaltyHint
        ? t("prep.freeUnknown", { hint: penaltyHint })
        : t("prep.ruleUnknown");
    const w = weatherFor(weather, state.date);
    const suit = suitability(w);
    const cost = costHTML(model, day);

    root.innerHTML = `<div class="page prep-page" data-prep>
      <header class="prep-head">
        <div class="prep-head-main">
          <span class="prep-eyebrow">${icon("checklist")}${esc(t("plan.prep"))}</span>
          <h1 class="prep-title" tabindex="-1">${esc(model.name)}</h1>
          <p class="prep-sub">${esc([model.region, model.address].filter(Boolean).join(" · "))}</p>
        </div>
        <div class="prep-actions">
          <button type="button" class="btn btn-sm" data-prep-act="print">${icon("printer")}${esc(t("prep.print"))}</button>
          <button type="button" class="btn btn-ghost btn-sm" data-prep-act="link">${icon("copy")}${esc(t("prep.copyLink"))}</button>
          <button type="button" class="btn btn-ghost btn-sm" data-prep-act="ics">${icon("calendar")}${esc(t("prep.calendar"))}</button>
          <a class="btn btn-ghost btn-sm" href="#/c/${esc(model.id)}">${icon("arrow-right")}${esc(t("common.detail"))}</a>
        </div>
      </header>

      <div class="prep-controls">
        <div class="field field-inline prep-datefield"><span>${esc(t("prep.dateLabel"))}</span><span data-prep-datefield></span></div>
        <div class="field field-inline prep-timefield"><span>${esc(t("prep.teeLabel"))}</span><span data-prep-timefield></span></div>
        <span class="prep-daytag">${esc(t("prep.dayTag", { w: weekdayName(round), d: day === "weekend" ? t("common.weekend") : t("common.weekday") }))}</span>
      </div>

      <div class="prep-grid">
        <section class="prep-block">
          <h2>${icon("calendar")}${esc(t("prep.schedule"))}</h2>
          <dl class="prep-facts">
            <div><dt>${esc(t("prep.round"))}</dt><dd>${esc(fmtDay(round))}</dd></div>
            <div><dt>${esc(t("prep.tee"))}</dt><dd>${state.tee ? esc(state.tee) : esc(t("prep.noTee"))}</dd></div>
            <div><dt>${esc(t("prep.cancelDeadline"))}</dt><dd class="${dl?.passed ? "is-warn" : ""}">${esc(deadlineText)}</dd></div>
            <div><dt>${esc(t("prep.people"))}</dt><dd>${esc(t("prep.peopleValue"))}</dd></div>
          </dl>
          <p class="prep-note">${esc(model.cancelRaw || t("prep.cancelUnknown"))}</p>
        </section>

        <section class="prep-block">
          <h2>${icon("pin")}${esc(t("prep.place"))}</h2>
          <dl class="prep-facts">
            ${model.address ? `<div><dt>${esc(t("facts.address"))}</dt><dd>${esc(model.address)}</dd></div>` : ""}
            ${model.ic ? `<div><dt>${esc(t("facts.ic"))}</dt><dd>${esc(model.ic)}</dd></div>` : ""}
            ${model.tel ? `<div><dt>${esc(t("facts.tel"))}</dt><dd><a class="link" href="tel:${esc(model.tel.replace(/[^\d+]/g, ""))}">${esc(model.tel)}</a></dd></div>` : ""}
          </dl>
          <div class="prep-links">
            ${model.tel ? `<a class="btn btn-ghost btn-sm" href="tel:${esc(model.tel.replace(/[^\d+]/g, ""))}">${icon("phone")}${esc(t("prep.call"))}</a>` : ""}
            ${model.lat != null && model.lng != null ? `<a class="btn btn-ghost btn-sm" href="https://www.google.com/maps?q=${model.lat},${model.lng}" target="_blank" rel="noopener noreferrer">${icon("pin")}${esc(t("prep.map"))}</a>` : ""}
            ${model.homepage ? `<a class="btn btn-ghost btn-sm" href="${esc(model.homepage)}" target="_blank" rel="noopener noreferrer">${icon("globe")}${esc(t("detail.homepage"))}</a>` : ""}
          </div>
        </section>

        <section class="prep-block">
          <h2>${icon("card")}${esc(t("prep.costTitle"))}</h2>
          ${cost}
        </section>

        <section class="prep-block">
          <h2>${icon("sun")}${esc(t("prep.weather"))}</h2>
          ${loading ? `<p class="prep-empty">${esc(t("plan.wxLoading"))}</p>`
            : w
              ? `<div class="prep-wx">
                  <div><b>${w.tMin != null && w.tMax != null ? `${Math.round(w.tMin)}~${Math.round(w.tMax)}℃` : esc(t("prep.tempUnknown"))}</b>
                  <span class="prep-suit suit-${suit?.level ?? "good"}">${esc(suit?.label ?? "")}</span></div>
                  <p>${esc(t("prep.wxLine", {
                    pop: w.pop != null ? `${w.pop}%` : t("common.unknown"),
                    precip: w.precip != null ? `${w.precip}mm` : t("common.unknown"),
                    wind: w.wind != null ? `${Math.round(w.wind)}km/h` : t("common.unknown"),
                  }))}</p>
                  <p class="prep-note">${esc((suit?.reasons ?? []).join(" · "))}</p>
                  <p class="prep-note">${esc(t("prep.sunLine", { rise: w.sunrise ? w.sunrise.slice(11) : "—", set: w.sunset ? w.sunset.slice(11) : "—" }))}</p>
                </div>`
              : `<p class="prep-empty">${esc(t("prep.wxOut"))}</p>`}
          ${model.weatherSummary.length ? `<div class="prep-storm"><b>${esc(t("prep.storm"))}</b><ul>${model.weatherSummary.map((s) => `<li>${esc(s)}</li>`).join("")}</ul></div>` : ""}
        </section>

        <section class="prep-block is-wide">
          <h2>${icon("golf")}${esc(t("prep.onsite"))}</h2>
          ${model.ops.length ? factsHTML(model.ops) : `<p class="prep-empty">${esc(t("prep.opsEmpty"))}</p>`}
        </section>

        <section class="prep-block is-wide">
          <h2>${icon("building")}${esc(t("prep.facilities"))}</h2>
          ${model.facilities.length ? factsHTML(model.facilities) : `<p class="prep-empty">${esc(t("prep.facEmpty"))}</p>`}
          ${model.rental ? `<p class="prep-note">${esc(t("prep.clubRental", { v: model.rental }))}</p>` : ""}
        </section>
      </div>

      ${model.note ? `<p class="prep-footnote">${esc(model.note)}</p>` : ""}
      <p class="prep-footnote">${esc(t("prep.footCount", { n: model.ops.length + model.facilities.length + (model.address ? 1 : 0) + (model.tel ? 1 : 0) + (model.weekdayFee != null || model.weekendFee != null ? 1 : 0), date: model.updated }))}</p>
      <p class="prep-footnote">CourseBrief · 코스브리프 · ${esc(courseUrl(model.id))}</p>
    </div>`;

    const dateHost = root.querySelector<HTMLElement>("[data-prep-datefield]");
    if (dateHost) {
      mountDateField(dateHost, {
        value: state.date,
        label: t("prep.dateLabel"),
        onChange: (iso) => {
          if (!iso || iso === state.date) return;
          state.date = iso;
          draw();
        },
      });
    }
    const timeHost = root.querySelector<HTMLElement>("[data-prep-timefield]");
    if (timeHost) {
      mountTimeField(timeHost, {
        value: state.tee,
        label: t("prep.teeLabel"),
        onChange: (hm) => {
          if (hm === state.tee) return;
          state.tee = hm;
          draw();
        },
      });
    }
  };

  root.addEventListener("click", (ev) => {
    const target = ev.target;
    if (!(target instanceof Element)) return;
    const act = target.closest<HTMLElement>("[data-prep-act]")?.dataset.prepAct;
    if (!act) return;
    if (act === "print") {
      window.print();
      return;
    }
    if (act === "link") {
      const url = `${courseUrl(model.id).replace(/#\/c\//, "#/prep/")}?d=${state.date}`;
      void copyText(url).then((ok) => {
        const box = root.querySelector<HTMLElement>("[data-prep-status]");
        if (box) box.textContent = ok ? t("prep.linkCopied") : t("data.shareFailed");
      });
      return;
    }
    if (act === "ics") {
      const round = parseISO(state.date) ?? today();
      const title = t("prep.icsTitle", { name: model.name });
      downloadIcs(
        `coursebrief-round-${model.id}.ics`,
        buildIcs({
          uid: `round-${model.id}-${isoOf(round)}`,
          title,
          date: round,
          time: state.tee || "07:30",
          description: `${model.name} · ${fmtDay(round)}${state.tee ? ` ${state.tee}` : ""}\n${model.address}\n${courseUrl(model.id)}`,
          url: courseUrl(model.id),
          alarmMinutes: 90,
        }),
      );
    }
  });

  draw();
  void loadWeather(model.lat, model.lng).then((days) => {
    weather = days;
    loading = false;
    draw();
  });
}
