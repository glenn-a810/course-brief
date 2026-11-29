/**
 * M6(2) — 일반 사용자용 `정보 오류·누락 제보` 창구.
 *
 * 이 사이트는 백엔드가 없는 정적 사이트다. 그래서 제보를 '접수'하는 척하지 않고,
 * 사용자가 쓴 내용을 그대로 담아 **GitHub 이슈 작성 페이지를 여는** 데까지만 한다
 * (로그인이 필요하면 '내용 복사'로 우회할 수 있게 둘 다 제공).
 *
 * 개인정보는 선택 항목 하나(회신용 연락처)뿐이고, 이슈 본문에 그대로 들어간다는 것을
 * 입력칸 옆에 적는다. 구장·항목·내용·현재 값은 제보 품질을 위해 자동으로 붙인다.
 */
import { icon, iconTile } from "./icons.js";
import { esc } from "./util.js";
import { copyText } from "./text.js";
import { t } from "./i18n.js";

export interface ReportCourse {
  id: string;
  name: string;
  sido: string;
  sigungu: string;
}

export interface ReportOptions {
  repoUrl: string;
  courses: ReportCourse[];
  /** `#/report?c={id}` 로 들어왔을 때 미리 고를 구장 */
  initialId?: string;
  initialField?: string;
}

/**
 * 제보 항목 — 상세 화면의 영역 이름과 맞춘다.
 * `value` 는 GitHub 이슈에 들어가는 한국어 원문, `key` 는 화면 표시용 다국어 키다.
 */
export const REPORT_FIELDS: ReadonlyArray<{ value: string; key: string }> = [
  { value: "요금·예약", key: "report.fieldFee" },
  { value: "코스 스펙", key: "report.fieldCourse" },
  { value: "현장 운영", key: "report.fieldOps" },
  { value: "부대시설", key: "report.fieldFacility" },
  { value: "위치·교통", key: "report.fieldLoc" },
  { value: "공지·브리핑", key: "report.fieldNotice" },
  { value: "클럽 렌탈", key: "report.fieldRental" },
  { value: "구장 기본 정보(명칭·주소·전화)", key: "report.fieldBasic" },
  { value: "기타", key: "report.fieldOther" },
];

function findCourse(courses: ReportCourse[], key: string): ReportCourse | null {
  if (!key) return null;
  return courses.find((c) => c.id === key) ?? courses.find((c) => c.name === key) ?? null;
}

export function renderReport(host: HTMLElement, opts: ReportOptions): void {
  const initial = findCourse(opts.courses, opts.initialId ?? "");
  const fields = [...REPORT_FIELDS];
  const fieldOptions = fields
    .map((f) => `<option value="${esc(f.value)}"${opts.initialField === f.value ? " selected" : ""}>${esc(t(f.key))}</option>`)
    .join("");

  host.innerHTML = `<div class="page report-page">
    <header class="page-head">
      ${iconTile("bell", "yellow", "lg")}
      <div class="page-head-text">
        <h1 class="page-title" tabindex="-1">${esc(t("report.title"))}</h1>
        <p class="page-lead">${esc(t("report.lead"))}</p>
      </div>
    </header>

    <form class="report-form" id="report-form" novalidate>
      <div class="report-grid">
        <label class="field">
          <span>${esc(t("report.course"))}</span>
          <input id="rp-course" type="text" list="rp-course-list" autocomplete="off"
                 placeholder="${esc(t("report.coursePh"))}" value="${esc(initial?.name ?? "")}">
          <small>${esc(t("report.courseHint"))}</small>
        </label>
        <label class="field">
          <span>${esc(t("report.field"))}</span>
          <select id="rp-field">${fieldOptions}</select>
        </label>
      </div>
      <datalist id="rp-course-list">
        ${opts.courses.map((c) => `<option value="${esc(c.name)}">${esc([c.sido, c.sigungu].filter(Boolean).join(" "))}</option>`).join("")}
      </datalist>

      <label class="field">
        <span>${esc(t("report.current"))} <small class="muted">${esc(t("report.optional"))}</small></span>
        <input id="rp-current" type="text" autocomplete="off" placeholder="${esc(t("report.currentPh"))}">
      </label>

      <label class="field">
        <span>${esc(t("report.bodyLabel"))} <b class="req">${esc(t("report.required"))}</b></span>
        <textarea id="rp-body" rows="6" placeholder="${esc(t("report.bodyPh"))}"></textarea>
      </label>

      <label class="field">
        <span>${esc(t("report.contact"))} <small class="muted">${esc(t("report.optional"))}</small></span>
        <input id="rp-contact" type="text" autocomplete="off" placeholder="${esc(t("report.contactPh"))}">
        <small>${esc(t("report.contactHint"))}</small>
      </label>

      <p class="report-error" id="rp-error" role="alert" hidden></p>

      <div class="report-preview">
        <span class="inline-fact-label">${esc(t("report.preview"))}</span>
        <pre class="pre" id="rp-preview"></pre>
      </div>

      <div class="report-actions">
        <button class="btn btn-primary" type="submit" id="rp-submit">${icon("external")}${esc(t("report.submit"))}</button>
        <button class="btn btn-ghost" type="button" id="rp-copy">${icon("copy")}${esc(t("report.copy"))}</button>
        <button class="btn btn-ghost" type="button" id="rp-reset">${esc(t("report.reset"))}</button>
      </div>
      <p class="report-status" id="rp-status" role="status"></p>

      <div class="callout">
        <strong>${icon("info")}${esc(t("report.howTitle"))}</strong>
        ${esc(t("report.howBody"))}
        <a class="link" href="${esc(opts.repoUrl)}/issues" target="_blank" rel="noopener noreferrer">${esc(t("report.openIssues"))}</a>
      </div>
    </form>
  </div>`;

  const form = host.querySelector<HTMLFormElement>("#report-form");
  const courseInput = host.querySelector<HTMLInputElement>("#rp-course");
  const fieldSelect = host.querySelector<HTMLSelectElement>("#rp-field");
  const currentInput = host.querySelector<HTMLInputElement>("#rp-current");
  const bodyInput = host.querySelector<HTMLTextAreaElement>("#rp-body");
  const contactInput = host.querySelector<HTMLInputElement>("#rp-contact");
  const preview = host.querySelector<HTMLElement>("#rp-preview");
  const error = host.querySelector<HTMLElement>("#rp-error");
  const status = host.querySelector<HTMLElement>("#rp-status");
  if (!form || !courseInput || !fieldSelect || !currentInput || !bodyInput || !contactInput || !preview) return;

  const matched = (): ReportCourse | null => findCourse(opts.courses, courseInput.value.trim());

  const compose = (): { title: string; body: string } => {
    const course = matched();
    const name = course?.name ?? (courseInput.value.trim() || "(구장 미지정)");
    const id = course ? ` (${course.id})` : "";
    const field = fieldSelect.value;
    const current = currentInput.value.trim();
    const body = bodyInput.value.trim();
    const contact = contactInput.value.trim();
    const title = `[제보] ${name} — ${field}`.slice(0, 120);
    const lines = [
      "### 정보 오류·누락 제보",
      "",
      `- **골프장**: ${name}${id}`,
      `- **항목**: ${field}`,
      ...(current ? [`- **현재 표시 값**: ${current}`] : []),
      ...(contact ? [`- **회신 연락처**: ${contact}`] : []),
      "",
      "**제보 내용**",
      "",
      body || "(내용을 적어 주세요)",
      "",
      "---",
      `출처: CourseBrief 정보 오류 제보 화면 (${course ? `https://coursebrief.pages.dev/#/c/${course.id}` : "https://coursebrief.pages.dev/#/report"})`,
    ];
    return { title, body: lines.join("\n") };
  };

  const paint = (): void => {
    preview.textContent = `${compose().title}\n\n${compose().body}`;
  };

  const showError = (msg: string): void => {
    if (!error) return;
    error.textContent = msg;
    error.hidden = !msg;
  };

  form.addEventListener("input", () => {
    showError("");
    paint();
  });
  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    if (!bodyInput.value.trim()) {
      showError(t("report.bodyRequired"));
      bodyInput.focus();
      return;
    }
    const { title, body } = compose();
    const url = `${opts.repoUrl}/issues/new?title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;
    window.open(url, "_blank", "noopener,noreferrer");
    if (status) status.textContent = t("report.opened");
  });
  host.querySelector("#rp-copy")?.addEventListener("click", () => {
    if (!bodyInput.value.trim()) {
      showError(t("report.bodyRequiredShort"));
      bodyInput.focus();
      return;
    }
    const { title, body } = compose();
    void copyText(`${title}\n\n${body}`).then((ok) => {
      if (status) status.textContent = ok ? t("report.copied") : t("report.copyFail");
    });
  });
  host.querySelector("#rp-reset")?.addEventListener("click", () => {
    courseInput.value = initial?.name ?? "";
    fieldSelect.selectedIndex = 0;
    currentInput.value = "";
    bodyInput.value = "";
    contactInput.value = "";
    showError("");
    if (status) status.textContent = "";
    paint();
    courseInput.focus();
  });

  paint();
}
