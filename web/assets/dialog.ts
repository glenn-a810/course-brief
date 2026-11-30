/**
 * 대화상자(<dialog>) 열기 — 초기 포커스에 테두리를 남기지 않는다.
 *
 * `showModal()` 은 브라우저가 "첫 포커스 가능 요소"로 포커스를 옮긴다. 예약 채널 바텀시트에서는
 * 그 첫 요소가 닫기(×) 버튼이라, 마우스·터치로 시트를 열어도 iOS Safari 가 이 프로그램적
 * 포커스에 `:focus-visible` 을 매칭해 파란 테두리를 그렸다(2026-11-30 제보).
 * WebKit 은 탭/터치 뒤에도 `:focus-visible` 이 남는 경우가 있어 CSS 만으로는 막을 수 없다.
 *
 * 그래서 열 때는
 *   1) 입력칸에 바로 커서가 필요하면 그 요소로, 아니면 대화상자 자신으로 포커스를 옮기고
 *      (`dialog[tabindex="-1"]` + CSS `dialog:focus { outline: none }`)
 *   2) 옮긴 요소에는 `data-focus-silent` 표시를 붙여 테두리·그림자를 끈다.
 * 사용자가 키보드(Tab·글자 입력)나 포인터로 직접 조작하기 시작하면 표시를 모두 지워
 * `:focus-visible` 규칙이 원래대로 살아난다(키보드 접근성 유지).
 */

let wired = false;

function clearMarks(): void {
  for (const el of document.querySelectorAll("[data-focus-silent]")) {
    el.removeAttribute("data-focus-silent");
  }
}

function wireOnce(): void {
  if (wired) return;
  wired = true;
  // 키보드·포인터로 직접 조작하는 순간부터는 표시를 남기지 않는다(캡처 단계 — 대상보다 먼저).
  document.addEventListener("keydown", clearMarks, true);
  document.addEventListener("pointerdown", clearMarks, true);
}

/** 포커스를 옮기되 포커스 테두리는 그리지 않는다 — 대화상자를 닫고 열어 준 버튼으로 돌아갈 때도 쓴다 */
export function silentFocus(el: HTMLElement): void {
  wireOnce();
  el.setAttribute("data-focus-silent", "");
  el.addEventListener("blur", () => el.removeAttribute("data-focus-silent"), { once: true });
  el.focus({ preventScroll: true });
}

/**
 * 대화상자를 모달로 연다.
 * @param focus 커서가 바로 필요한 입력칸. 없으면 대화상자 자신이 포커스를 받는다.
 */
export function openModal(dialog: HTMLDialogElement, focus?: HTMLElement | null): void {
  wireOnce();
  if (typeof dialog.showModal === "function") {
    if (!dialog.open) dialog.showModal();
  } else {
    dialog.setAttribute("open", "");
  }
  if (!dialog.hasAttribute("tabindex")) dialog.setAttribute("tabindex", "-1");
  // 브라우저가 자동으로 잡은 첫 요소(닫기 × 등)는 포커스를 빼앗기 전에 표시를 남겨 둔다.
  // iOS Safari 에서는 dialog.focus() 가 무시될 수 있어, 그때도 테두리가 뜨지 않게 하는 안전장치다.
  const auto = document.activeElement;
  if (auto instanceof HTMLElement && auto !== dialog && dialog.contains(auto)) {
    auto.setAttribute("data-focus-silent", "");
  }
  if (focus) silentFocus(focus);
  else dialog.focus({ preventScroll: true });
}
