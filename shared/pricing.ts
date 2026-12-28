/**
 * 카트비 청구 단위와 4인 팀 합계 — 계산기·목록 총액 정렬·비교표·준비 카드가
 * 모두 이 함수 하나를 쓴다(같은 규칙으로 합산한다).
 *
 *  - per_person : 카트비가 1인당 요금(예: 일산스프링힐스 20,000원 → 4인 80,000원)
 *  - per_team   : 카트비가 팀(4인 1대)당 1회 요금
 *  - included   : 그린피에 카트비가 포함(따로 더하지 않는다)
 *  - unknown    : 단위를 확인하지 못함 → 합계에서 빼고 '미확인'으로 밝힌다
 */

export type CartUnit = "per_person" | "per_team" | "included" | "unknown";

export const CART_UNITS: readonly CartUnit[] = ["per_person", "per_team", "included", "unknown"];

export function isCartUnit(value: unknown): value is CartUnit {
  return value === "per_person" || value === "per_team" || value === "included" || value === "unknown";
}

/** 저장값이 없거나 알 수 없으면 unknown — 팀당으로 추측하지 않는다 */
export function normalizeCartUnit(value: unknown): CartUnit {
  return isCartUnit(value) ? value : "unknown";
}

/**
 * 카트비 합계(팀 기준) — 단위에 따라 1인당×인원, 팀당 1회, 포함 0.
 * 금액이 없거나 단위를 모르면 null(합계에서 제외).
 */
export function cartCost(
  cart: number | null | undefined,
  unit: CartUnit,
  players: number,
): number | null {
  if (unit === "included") return 0;
  if (cart == null || !Number.isFinite(cart) || cart <= 0) return null;
  if (unit === "per_person") return cart * players;
  if (unit === "per_team") return cart;
  return null;
}

export interface TeamTotalInput {
  /** 1인 그린피 */
  greenPerPerson: number | null | undefined;
  players: number;
  cart?: number | null;
  cartUnit: CartUnit;
  caddie?: number | null;
  caddieNone?: boolean;
}

export interface TeamTotalResult {
  /** 팀 합계 — 그린피가 없으면 null */
  total: number | null;
  /** 카트비 합계(단위 반영). 포함이면 0, 단위 미확인·금액 없음이면 null */
  cartAmount: number | null;
  /** 카트 금액은 있으나 청구 단위를 확인하지 못해 합계에서 뺐다 */
  cartUnitUnknown: boolean;
  cartMissing: boolean;
  caddieMissing: boolean;
}

/** 4인 팀 합계 — 그린피 × 인원 + 카트(확인된 단위) + 캐디피(팀 기준 1회) */
export function teamTotal(input: TeamTotalInput): TeamTotalResult {
  const green = input.greenPerPerson != null ? input.greenPerPerson * input.players : null;
  const unit = normalizeCartUnit(input.cartUnit);
  const cartAmount = cartCost(input.cart, unit, input.players);
  const caddieAmount = input.caddieNone ? 0 : (input.caddie ?? null);
  const cartUnitUnknown = unit === "unknown";
  const cartMissing = input.cart == null && unit !== "included";
  const caddieMissing = caddieAmount == null;
  if (green == null) {
    return { total: null, cartAmount, cartUnitUnknown, cartMissing, caddieMissing };
  }
  return {
    total: green + (cartAmount ?? 0) + (caddieAmount ?? 0),
    cartAmount,
    cartUnitUnknown,
    cartMissing,
    caddieMissing,
  };
}
