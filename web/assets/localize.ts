/**
 * 구장 데이터 번역(선택) — `courses/*.json` 의 `i18n.en` / `i18n.jp` 를 화면 언어에 맞춰 덮어쓴다.
 *
 * 원칙
 *  - 번역은 **추가 데이터**다. 없는 키는 한국어 원문을 그대로 쓴다(빈칸을 만들지 않는다).
 *  - 번역 객체는 원문과 같은 구조를 따른다. 문자열만 덮어쓰고, 객체·배열은 같은 자리끼리
 *    재귀적으로 합친다(배열은 길이가 같을 때만 자리끼리 합친다 — 순서가 바뀐 배열은 건드리지 않는다).
 *  - 언어 코드는 화면 코드(`en` / `ja`)를 쓰고, 파일 키만 `jp` 다(`i18n.en` / `i18n.jp`).
 *  - 필터·정렬은 한국어 원본으로 계산한다. 그래서 이 함수는 **그리는 순간에만** 쓰고,
 *    `state.index` 같은 공유 상태에는 절대 덮어쓰지 않는다.
 *
 * 예)  구장 JSON
 *      "i18n": { "en": { "master": { "address": "123 Golf-ro, ..." },
 *                        "briefing": { "course_notes": "..." } } }
 *      → 화면 언어가 English 면 주소·코스 메모만 영어로, 나머지는 한국어 원문으로 보인다.
 */
import type { CourseI18n } from "../../shared/types";

export type DataLang = "ko" | "en" | "ja";

/** 화면 언어 → 구장 JSON 의 번역 키 */
const LANG_KEY: Record<"en" | "ja", keyof CourseI18n> = { en: "en", ja: "jp" };

function isPlainObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

/** 덮어쓸 수 있는 잎 값 — 문자열/숫자만. 구조를 바꾸는 값(객체를 문자열로)은 무시한다 */
function isLeaf(v: unknown): v is string | number {
  return typeof v === "string" || typeof v === "number";
}

function mergeValue(base: unknown, over: unknown): unknown {
  if (isLeaf(over)) {
    // 번역이 빈 문자열이면 원문을 남긴다(빈칸이 생기지 않게)
    if (typeof over === "string" && !over.trim()) return base;
    return isLeaf(base) || base === null || base === undefined ? over : base;
  }
  if (Array.isArray(over)) {
    if (!Array.isArray(base) || base.length !== over.length) return base;
    return base.map((item, i) => mergeValue(item, over[i]));
  }
  if (isPlainObject(over)) {
    if (!isPlainObject(base)) return base;
    const out: Record<string, unknown> = { ...base };
    for (const [k, v] of Object.entries(over)) {
      if (k === "i18n") continue;
      out[k] = k in out ? mergeValue(out[k], v) : v;
    }
    return out;
  }
  return base;
}

/**
 * 값에 `i18n[langKey]` 번역이 있으면 번역을 덮어쓴 **사본**을, 없으면 받은 값을 그대로 돌려준다.
 * 한국어 화면이거나 번역이 없으면 복사조차 하지 않는다(목록 540곳을 그릴 때 비용 0).
 */
export function localized<T>(value: T, lang: DataLang = "ko"): T {
  if (lang === "ko" || !isPlainObject(value)) return value;
  const dict = (value as Record<string, unknown>).i18n;
  if (!isPlainObject(dict)) return value;
  const over = dict[LANG_KEY[lang]];
  if (!isPlainObject(over)) return value;
  return mergeValue(value, over) as T;
}

/** 번역 객체가 비어 있는지 — 데이터 점검용 */
export function hasTranslation(value: unknown, lang: Exclude<DataLang, "ko">): boolean {
  if (!isPlainObject(value) || !isPlainObject(value.i18n)) return false;
  const over = value.i18n[LANG_KEY[lang]];
  return isPlainObject(over) && Object.keys(over).length > 0;
}
