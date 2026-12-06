/**
 * M2 — 위치·교통 영역.
 *
 * 기본·입지의 '소재'(주소·최단 IC)와 역할을 나눠, 여기서는 **찾아가는 방법**만 다룬다:
 * 주소 복사 → 지도 앱 3종(네이버·카카오·구글) → 최단 IC·좌표 → 주차 → 셔틀·대중교통.
 *
 * 데이터 원칙
 *  - 주차는 `facilities.parking.value` 처럼 **공식 안내에서 확인된 값만** 쓴다.
 *    근거 문장에서 '주차'라는 낱말만 보고 뽑아낸 조각(보통 하차 동선·약관 문구)은
 *    512곳 중 9곳뿐이고 오탐이 섞여 있어 값으로 쓰지 않는다 — 없는 곳은 '미확인'으로 적는다.
 *  - 값이 없을 때 칸을 없애지 않는다. '미확인'과 '없음'은 다르고, 라운드 전날 확인이
 *    필요한 정보라 전화 안내와 함께 자리를 지킨다.
 *  - 좌표·지도 링크는 값이 아니라 계산이므로 좌표가 없으면 해당 버튼만 뺀다.
 *
 * 딥링크(0원·정확)만 쓴다. 실시간 소요시간은 이동 API 키가 필요해 넣지 않는다.
 */
import { icon, iconTile } from "./icons.js";
import { esc } from "./util.js";
import { t, membership } from "./i18n.js";
import { isAdmin } from "./admin.js";

export interface SectionRow {
  /** `회원제` | `대중제` | `비회원제` */
  type: string;
  holes: number;
  addressRoad: string;
  addressLot: string;
  tel: string | null;
  separate: boolean;
}

export interface LocationModel {
  id: string;
  name: string;
  /** 시도 · 시군구 (지도 검색어 보조) */
  region: string;
  /** 도로명주소(없으면 빈 문자열) */
  addressRoad: string;
  /** 지번주소(없으면 빈 문자열) */
  addressLot: string;
  /** `road_unassigned`=도로명 미부여, `lot_area_only`=지번이 '일원' 표기 */
  addressFlag: string;
  addressSource: string;
  /** 주소 확인일(YYYY-MM-DD) */
  addressCheckedAt: string;
  /** 회원제·대중제 혼재 구장의 구분별 목록(없으면 빈 배열) */
  sections: SectionRow[];
  ic: { name: string; km: number | null } | null;
  icNote: string;
  lat: number | null;
  lng: number | null;
  /** 확인된 주차 안내(없으면 빈 문자열) */
  parking: string;
  /** 확인된 셔틀·대중교통 안내(없으면 빈 문자열) */
  transit: string;
  tel: string | null;
}

/** 지도 앱 링크 — 출발지는 지도 앱의 현재 위치를 쓴다(사이트는 위치를 묻지 않는다) */
export function mapLinks(m: Pick<LocationModel, "name" | "addressRoad" | "addressLot" | "region" | "lat" | "lng">): {
  naver: string;
  kakao: string;
  google: string;
} {
  const base = m.addressRoad || m.addressLot || m.region;
  const query = [m.name, base].filter(Boolean).join(" ");
  const hasGeo = m.lat != null && m.lng != null;
  const lat = m.lat ?? 0;
  const lng = m.lng ?? 0;
  return {
    naver: `https://map.naver.com/p/search/${encodeURIComponent(base || m.name)}`,
    kakao: hasGeo
      ? `https://map.kakao.com/link/to/${encodeURIComponent(m.name)},${lat},${lng}`
      : `https://map.kakao.com/link/search/${encodeURIComponent(query)}`,
    google: hasGeo
      ? `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`
      : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`,
  };
}

/** 좌표 표기 — 복사·표시에 같은 소수를 쓴다(6자리는 약 10cm) */
export function coordText(lat: number, lng: number): string {
  return `${lat.toFixed(6)},${lng.toFixed(6)}`;
}

function copyBtn(text: string, label: string, smallLabel = ""): string {
  const text0 = smallLabel || t("common.copy");
  return `<button type="button" class="copy-inline" data-copy="${esc(text)}" data-copy-label="${esc(label)}">${icon("copy")}${esc(text0)}</button>`;
}

// 언어를 바꿔도 다시 번역되도록 상수 대신 함수로 둡니다(2026-12-07).
const unknownHtml = () => `<span class="loc-unknown">${t("common.unknown")}</span>`;

export function locationSection(m: LocationModel): string {
  const links = mapLinks(m);
  const hasGeo = m.lat != null && m.lng != null;
  const tel = m.tel ? m.tel.replace(/[^\d+]/g, "") : "";

  /* 도로명·지번을 같이 적는다(2026-11-30). 도로명이 없는 사업 예정지는 그 사유를 글로 적고
     지번으로 찾도록 안내한다 — 칸을 비우지 않는다. */
  const road = m.addressRoad || "";
  const lot = m.addressLot || "";
  const roadRow = road
    ? `<div class="loc-addr-row">
        <span class="loc-label">${esc(t("loc.road"))}</span>
        <p class="loc-addr">${esc(road)}</p>
        <div class="loc-card-actions">${copyBtn(road, t("loc.road"))}</div>
      </div>`
    : `<div class="loc-addr-row">
        <span class="loc-label">${esc(t("loc.road"))}</span>
        <p class="loc-addr loc-unknown">${esc(t("loc.roadUnassigned"))}</p>
        <p class="loc-sub">${esc(t("loc.roadUnassignedHint"))}</p>
      </div>`;
  const lotRow = lot
    ? `<div class="loc-addr-row">
        <span class="loc-label">${esc(t("loc.lot"))}</span>
        <p class="loc-addr">${esc(lot)}</p>
        ${m.addressFlag === "lot_area_only" ? `<p class="loc-sub">${esc(t("loc.lotAreaNote"))}</p>` : ""}
        <div class="loc-card-actions">${copyBtn(lot, t("loc.lot"))}</div>
      </div>`
    : `<div class="loc-addr-row">
        <span class="loc-label">${esc(t("loc.lot"))}</span>
        <p class="loc-addr loc-unknown">${esc(t("common.unknown"))}</p>
        <p class="loc-sub">${esc(t("loc.noAddressHint"))}</p>
      </div>`;

  const addressBlock = `<div class="loc-card">
      <span class="loc-label">${esc(t("loc.address"))}</span>
      ${roadRow}
      ${lotRow}
      ${m.addressSource && isAdmin() ? `<p class="source-line">${esc(m.addressSource)}</p>` : ""}
    </div>`;

  const mapsBlock = `<div class="loc-maps" role="group" aria-label="${esc(t("loc.mapAria"))}">
      <a class="loc-map" href="${esc(links.naver)}" target="_blank" rel="noopener noreferrer">
        <b>${esc(t("loc.naver"))}</b><span>${esc(t("loc.go"))}</span>
      </a>
      <a class="loc-map" href="${esc(links.kakao)}" target="_blank" rel="noopener noreferrer">
        <b>${esc(t("loc.kakao"))}</b><span>${esc(t("loc.go"))}</span>
      </a>
      <a class="loc-map" href="${esc(links.google)}" target="_blank" rel="noopener noreferrer">
        <b>${esc(t("loc.google"))}</b><span>${esc(t("loc.go"))}</span>
      </a>
    </div>`;

  const icValue = m.ic
    ? `${esc(m.ic.name)}${m.ic.km != null ? ` <b>${esc(String(m.ic.km))}km</b>` : ""}`
    : unknownHtml();

  const rows: string[] = [
    `<div class="mini-fact"><span>${esc(t("loc.ic"))}</span><b>${icValue}</b></div>`,
  ];
  if (hasGeo) {
    const lat = m.lat as number;
    const lng = m.lng as number;
    rows.push(`<div class="mini-fact"><span>${esc(t("loc.coord"))}</span><b>${esc(lat.toFixed(4))}, ${esc(lng.toFixed(4))} ${copyBtn(coordText(lat, lng), t("loc.coord"))}</b></div>`);
  } else {
    rows.push(`<div class="mini-fact"><span>${esc(t("loc.coord"))}</span><b>${unknownHtml()}</b></div>`);
  }
  rows.push(
    `<div class="mini-fact"><span>${esc(t("loc.parking"))}</span><b>${m.parking ? esc(m.parking) : unknownHtml()}</b></div>`,
  );
  rows.push(
    `<div class="mini-fact"><span>${esc(t("loc.transit"))}</span><b>${m.transit ? esc(m.transit) : unknownHtml()}</b></div>`,
  );

  const missing = [!m.parking, !m.transit].filter(Boolean).length;
  const target = tel
    ? `<a class="link" href="tel:${esc(tel)}">${esc(m.tel ?? "")}</a>`
    : esc(t("loc.course"));

  const sectionsBlock = m.sections.length
    ? `<div class="loc-card is-sections">
        <span class="loc-label">${esc(t("mixed.title"))}</span>
        <p class="loc-sub">${esc(t("mixed.desc"))}</p>
        <div class="table-wrap">
          <table class="data-table mixed-table">
            <thead><tr>
              <th scope="col">${esc(t("mixed.type"))}</th>
              <th scope="col">${esc(t("mixed.holes"))}</th>
              <th scope="col">${esc(t("loc.road"))}</th>
              <th scope="col">${esc(t("loc.lot"))}</th>
              <th scope="col">${esc(t("mixed.tel"))}</th>
            </tr></thead>
            <tbody>
              ${m.sections
                .map((s) => {
                  const t0 = s.tel ? s.tel.replace(/[^\d+]/g, "") : "";
                  return `<tr>
                    <th scope="row">${esc(membership(s.type))}${s.separate ? `<span class="mixed-tag">${esc(t("mixed.separate"))}</span>` : ""}</th>
                    <td>${esc(String(s.holes))}</td>
                    <td>${s.addressRoad ? esc(s.addressRoad) : `<span class="loc-unknown">${esc(t("loc.roadUnassigned"))}</span>`}</td>
                    <td>${s.addressLot ? esc(s.addressLot) : `<span class="loc-unknown">${esc(t("common.unknown"))}</span>`}</td>
                    <td>${t0 ? `<a class="link" href="tel:${esc(t0)}">${esc(s.tel ?? "")}</a>` : `<span class="loc-unknown">${esc(t("common.unknown"))}</span>`}</td>
                  </tr>`;
                })
                .join("")}
            </tbody>
          </table>
        </div>
        <p class="source-line">${esc(t("mixed.source"))}</p>
      </div>`
    : "";

  return `<section class="section" id="s-loc" aria-labelledby="s-loc-h">
    <div class="section-head">
      <h2 id="s-loc-h">${iconTile("pin", "teal", "sm")}${esc(t("loc.title"))}</h2>
      <p class="section-desc">${esc(t("loc.desc"))}</p>
    </div>
    <div class="section-body">
      <div class="loc-grid">
        ${addressBlock}
        <div class="loc-card is-maps">
          <span class="loc-label">${esc(t("loc.mapLabel"))}</span>
          ${mapsBlock}
          <p class="loc-sub">${esc(t("loc.originNote"))}</p>
        </div>
      </div>
      <div class="mini-facts">${rows.join("")}</div>
      ${sectionsBlock}
      ${m.icNote ? `<p class="source-line">${esc(m.icNote)}</p>` : ""}
      ${
        missing
          ? `<p class="loc-hint">${icon("info")}<span>${t("loc.missingHint", { target })}</span></p>`
          : ""
      }
    </div>
  </section>`;
}
