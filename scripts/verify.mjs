#!/usr/bin/env node
/**
 * 빌드 산출물 검증 (의존성 0). CI·배포 전 게이트로 사용.
 *   npm run build && npm run verify
 */
import { readFile, readdir, stat, access } from "node:fs/promises";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const dist = path.join(root, "dist");
const errors = [];
const notes = [];
const ok = (cond, msg) => { if (!cond) errors.push(msg); else notes.push(msg); };
const exists = async (p) => { try { await access(p); return true; } catch { return false; } };
const listFiles = async (dir) => {
  const out = [];
  for (const e of await readdir(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...(await listFiles(p)));
    else out.push(p);
  }
  return out;
};

// 0) TypeScript 소스 구조 (웹·Functions 모두 .ts)
const tsconfig = JSON.parse(await readFile(path.join(root, "tsconfig.json"), "utf8"));
ok(tsconfig.compilerOptions?.strict === true, "tsconfig strict: true");
ok(tsconfig.compilerOptions?.noImplicitAny === true, "tsconfig noImplicitAny: true");
ok(tsconfig.compilerOptions?.skipLibCheck === true, "tsconfig skipLibCheck: true");
ok(await exists(path.join(root, "shared/types/index.ts")), "shared/types/index.ts 존재");

for (const f of ["web/assets/app.ts", "web/assets/search.ts", "web/assets/util.ts", "web/assets/theme.ts",
                 "web/assets/admin.ts",
                 "functions/api/search.ts", "functions/tsconfig.json", "package-lock.json"]) {
  ok(await exists(path.join(root, f)), `${f} 존재`);
}
ok(!(await exists(path.join(root, "functions/api/search.js"))), "functions/api/search.js 없음 (TS 전환 완료)");

const webSources = await listFiles(path.join(root, "web"));
const webJs = webSources.filter((f) => f.endsWith(".js")).map((f) => path.relative(root, f));
ok(webJs.length === 0, `web/ 에 .js 소스 없음${webJs.length ? " — " + webJs.slice(0, 5).join(", ") : ""}`);

const pkg = JSON.parse(await readFile(path.join(root, "package.json"), "utf8"));
ok(Boolean(pkg.devDependencies?.typescript), "devDependencies.typescript");
ok(Boolean(pkg.devDependencies?.esbuild), "devDependencies.esbuild");
ok(typeof pkg.scripts?.typecheck === "string", "scripts.typecheck");
ok(typeof pkg.scripts?.build === "string" && pkg.scripts.build.includes("typecheck"), "scripts.build = typecheck 후 빌드");

// 1) 정적 자산 — JS·CSS 는 내용 해시가 붙은 파일명이어야 한다(F-14 캐시 버스팅)
for (const f of ["index.html", "robots.txt", "_headers",
                 "data/v29/index.json", "data/v29/schema.md",
                 "data/v29/clusters.json", "data/v29/sido.json", "data/v29/rental_providers.json",
                 "data/v29/alerts.json", "data/v29/booking_rules.json"]) {
  ok(await exists(path.join(dist, f)), `dist/${f} 존재`);
}
const assetFiles = await readdir(path.join(dist, "assets"));
const hashedJs = assetFiles.filter((f) => /^app\.[0-9a-f]{10}\.js$/.test(f));
const hashedCss = assetFiles.filter((f) => /^style\.[0-9a-f]{10}\.css$/.test(f));
ok(hashedJs.length === 1, `dist/assets 해시 번들 ${hashedJs.join(", ") || "없음"}`);
ok(hashedCss.length === 1, `dist/assets 해시 스타일 ${hashedCss.join(", ") || "없음"}`);
ok(!assetFiles.includes("app.js") && !assetFiles.includes("style.css"), "해시 없는 app.js·style.css 없음");

// 1-1) 웹 번들 (TypeScript → esbuild)
const bundlePath = path.join(dist, "assets", hashedJs[0] ?? "app.js");
const bundle = (await exists(bundlePath)) ? await readFile(bundlePath, "utf8") : "";
ok(bundle.length > 20 * 1024, `dist/assets/app.js 번들 ${(bundle.length / 1024).toFixed(1)}KB`);
ok(bundle.includes("LocalSearchAdapter") && bundle.includes("EsSearchAdapter"), "app.js 에 검색 어댑터 포함");
ok(!/\/workspace\/|clones\/[0-9a-f]{8}-|ehyunmin|glenn\.nullanswer|@glenn/.test(bundle), "app.js 에 내부 경로·개인정보 없음");
const distAssets = await readdir(path.join(dist, "assets"));
ok(!distAssets.some((f) => f.endsWith(".ts")), "dist/assets 에 .ts 없음");

// 1-2) 테마 전환 (라이트/다크) — 첫 페인트 전 초기화 · 토글 · 팔레트 중복 여부
const html = await readFile(path.join(dist, "index.html"), "utf8");
ok(hashedJs.length === 1 && html.includes(`assets/${hashedJs[0]}`), "index.html 이 해시 번들을 참조");
ok(hashedCss.length === 1 && html.includes(`assets/${hashedCss[0]}`), "index.html 이 해시 스타일을 참조");
ok(html.includes('id="theme-toggle"'), "index.html 테마 전환 버튼");
ok(html.includes('localStorage.getItem("coursebrief-theme")'), "index.html 테마 초기화 스크립트");
ok(
  html.indexOf('localStorage.getItem("coursebrief-theme")') < html.indexOf('rel="stylesheet"'),
  "테마 초기화가 스타일시트보다 먼저 실행(첫 페인트 전 적용)",
);
ok(bundle.includes("coursebrief-theme"), "app.js 에 테마 전환 로직 포함");
const headers = await readFile(path.join(dist, "_headers"), "utf8");
// _headers 는 '경로 → 헤더들' 블록의 나열이다. 경로별로 봐야 한다(예: /embed/* 의 CSP 는 그 경로에만 적용).
const headerBlocks = headers
  .split(/\n\s*\n/)
  .map((b) => b.split("\n").map((l) => l.trim()).filter(Boolean))
  .filter((b) => b.length);
const blockFor = (p) => headerBlocks.find((b) => b[0] === p) ?? [];
const headerIn = (p, name) => blockFor(p).find((l) => new RegExp(`^!?\\s*${name}\\s*:?`, "i").test(l)) ?? "";
const globalCsp = headerIn("/*", "Content-Security-Policy");
const csp = globalCsp;
ok(
  !csp || /'unsafe-inline'/.test(csp) || /script-src[^;]*'sha256-/.test(csp),
  csp ? `CSP 가 인라인 테마 초기화 스크립트를 허용 — ${csp.trim().slice(0, 72)}` : "_headers 에 전역 CSP 없음 — 인라인 테마 초기화 스크립트 허용",
);

/* 1-3) 관리자 모드 — 출처는 관리자에게만. 진입은 비밀번호 입력이고 평문은 산출물에 없다 */
ok(html.includes('id="admin-password"') && html.includes('type="password"'), "index.html 관리자 비밀번호 입력 필드");
ok(html.includes('id="admin-open"') && html.includes('id="admin-badge"'), "index.html 관리자 진입 버튼·배지");
ok(bundle.includes("coursebrief-admin"), "app.js 에 관리자 상태 저장 키");
ok(/[0-9a-f]{64}/.test(bundle), "app.js 에 SHA-256 해시 상수(64hex)");
ok(/subtle\.digest\(\s*"SHA-256"/.test(bundle), "app.js 에서 Web Crypto SHA-256 비교");
ok(!bundle.includes("admin=1"), "URL 파라미터(?admin=1) 진입 제거");
const webSourceText = (await Promise.all(
  (await listFiles(path.join(root, "web")))
    .filter((f) => f.endsWith(".ts") || f.endsWith(".html"))
    .map((f) => readFile(f, "utf8")),
)).join("\n");
ok(!/A810Labs/.test(bundle) && !/A810Labs/.test(webSourceText), "관리자 비밀번호 평문이 소스·산출물에 없음");

const css = await readFile(path.join(dist, "assets", hashedCss[0] ?? "style.css"), "utf8");
ok(/:root\[data-theme="light"\]\s*\{/.test(css) && /:root\[data-theme="dark"\]\s*\{/.test(css), "style.css data-theme 변수 블록");
ok(
  !/@media \(prefers-color-scheme: dark\)\s*\{\s*:root\s*\{/.test(css),
  '시스템 다크 블록이 수동 라이트 선택을 덮지 않음(:not([data-theme="light"]))',
);
// 시스템 다크 블록과 수동 다크 블록의 팔레트 값이 같아야 한다(한쪽만 고쳐 생기는 불일치 방지)
const darkPalettes = [...css.matchAll(/:root:not\(\[data-theme="light"\]\)\s*\{([^}]*)\}|:root\[data-theme="dark"\]\s*\{([^}]*)\}/g)]
  .map((m) => m[1] ?? m[2] ?? "")
  .filter((body) => body.includes("--bg:"))
  .map((body) => body.split(";").map((d) => d.replace(/\s+/g, " ").trim()).filter(Boolean).sort().join(";"));
ok(
  darkPalettes.length === 2 && darkPalettes[0] === darkPalettes[1],
  `다크 팔레트 두 블록(시스템·수동) 값 일치 (${darkPalettes.length}개 블록)`,
);

// 2) 인덱스
const index = JSON.parse(await readFile(path.join(dist, "data/v29/index.json"), "utf8"));
const courses = index.courses || [];
ok(courses.length === 540, `index courses = ${courses.length} (540 기대)`);
ok(index.dataset?.counts?.total === courses.length, "dataset.counts.total == courses.length");
ok(new Set(courses.map((c) => c.id)).size === courses.length, "course id 중복 없음");

const statusCount = courses.reduce((a, c) => ((a[c.status] = (a[c.status] || 0) + 1), a), {});
for (const [k, v] of Object.entries({ operating: 512, suspended: 1, closed: 2, under_construction: 5, planned: 19, cancelled: 1 })) {
  ok(statusCount[k] === v, `status ${k} = ${statusCount[k]} (${v} 기대)`);
}

const indexSize = (await stat(path.join(dist, "data/v29/index.json"))).size;
// 2026-11-29: 540곳 EN/JP 목록 요약(i18n)이 붙어 365KB(gzip 58KB)가 됐다 — 상한을 400KB 로 올린다.
ok(indexSize <= 400 * 1024, `index.json ${(indexSize / 1024).toFixed(1)}KB ≤ 400KB`);
const indexI18n = index.courses.filter((c) => c.i18n?.en?.name && c.i18n?.jp?.name).length;
ok(indexI18n >= 530, `index 목록 번역 요약 ${indexI18n}곳 ≥ 530`);

// 3) 구장 파일
const dir = path.join(dist, "data/v29/courses");
const files = (await readdir(dir)).filter((f) => f.endsWith(".json"));
ok(files.length === 540, `courses/*.json = ${files.length}개`);
const KEYS = ["course_id", "meta", "master", "course", "fee", "cancel", "ops", "facilities", "rental", "briefing", "collection", "coverage"];
let keyIssues = 0;
let marketCount = 0;
let marketPriced = 0;
const marketNullIds = [];
let i18nCount = 0;
let i18nBroken = 0;
let ratingCount = 0;
let ratingBad = 0;
let legacyRating = 0;
/** 번역 잎의 경로가 한국어 원문에 실제로 있는가 — 없는 경로는 화면에 아무 일도 하지 않는다 */
function resolves(base, path) {
  let cur = base;
  for (const key of path) {
    if (Array.isArray(cur) && typeof key === "number") {
      if (key >= cur.length) return false;
      cur = cur[key];
    } else if (cur && typeof cur === "object" && key in cur) {
      cur = cur[key];
    } else {
      return false;
    }
  }
  return true;
}
function scanI18n(base, node, path = []) {
  // `data:rules` 가 만드는 파생 필드는 번역이 먼저 들어와도 된다(빌드 뒤 rules 가 채운다)
  const derived = path[0] === "cancel" && ["parsed_open", "parsed_cancel", "weather_summary"].includes(path[1]);
  let broken = 0;
  for (const [key, value] of Object.entries(node)) {
    const p = [...path, Array.isArray(node) ? Number(key) : key];
    if (value && typeof value === "object") broken += scanI18n(base, value, p);
    else if (!derived) broken += resolves(base, p) ? 0 : 1;
  }
  return broken;
}
for (const f of files) {
  const obj = JSON.parse(await readFile(path.join(dir, f), "utf8"));
  if (KEYS.some((k) => !(k in obj)) || obj.course_id + ".json" !== f) keyIssues++;
  const market = obj.fee?.market;
  if (market && typeof market === "object") marketCount++;
  if (market && (market.weekday_min != null || market.weekend_min != null)) marketPriced++;
  if (market === null) marketNullIds.push(obj.course_id);
  if (obj.i18n?.en && obj.i18n?.jp) {
    i18nCount++;
    i18nBroken += scanI18n(obj, obj.i18n.en) + scanI18n(obj, obj.i18n.jp);
  }
  // 평점은 5점 만점(구글맵) — 0 초과 5 이하만, 옛 10점 필드는 남아 있으면 안 된다
  const rv = obj.briefing?.review;
  if (rv?.score_5 != null) {
    ratingCount++;
    if (!(typeof rv.score_5 === "number" && rv.score_5 > 0 && rv.score_5 <= 5)) ratingBad++;
  }
  if (rv?.score_10 != null) legacyRating++;
}
ok(ratingCount >= 500, `구글맵 평점(5점 만점) ${ratingCount}곳 ≥ 500`);
ok(ratingBad === 0, `평점 범위 0 < score_5 ≤ 5 (위반 ${ratingBad}건)`);
ok(legacyRating === 0, `10점 만점 잔여 필드 없음 (${legacyRating}건)`);
ok(courses.every((c) => c.rating == null || (c.rating > 0 && c.rating <= 5)), "index rating 도 0 < 값 ≤ 5");
ok(marketCount >= 500, `관측최저가 fee.market ${marketCount}곳 ≥ 500`);
ok(marketPriced >= 370, `관측최저가 값 보유 ${marketPriced}곳 ≥ 370`);
// 상세에서 관측최저가를 비운(fee.market = null) 구장은 목록 index.json 에도 green_fee(basis=market)가 남지 않아야 한다.
const indexById = new Map(courses.map((c) => [c.id, c]));
const marketNullInIndex = marketNullIds.filter((id) => indexById.get(id)?.green_fee?.basis === "market");
ok(marketNullInIndex.length === 0,
  `관측최저가 없는(fee.market null) 구장 ${marketNullIds.length}곳은 index green_fee.basis 가 market 이 아님` +
  (marketNullInIndex.length ? ` — ${marketNullInIndex.slice(0, 5).join(", ")}` : ""));
ok(i18nCount >= 530, `구장 본문 번역 i18n.en/jp ${i18nCount}곳 ≥ 530`);
ok(i18nBroken === 0, `번역 경로가 원문과 모두 맞물림${i18nBroken ? ` — 맞지 않는 잎 ${i18nBroken}개` : ""}`);
ok(keyIssues === 0, `12키 구조·파일명 일치 (문제 ${keyIssues}건)`);

// 4) 금지 문자열 (개인정보·내부 경로)
const banned = /[가-힣]{2,4}\s*님\s*비서|clones\/[0-9a-f]{8}-|\/workspace\/|@glenn|ehyunmin|glenn\.nullanswer/;
let leaked = [];
for (const f of files) {
  const txt = await readFile(path.join(dir, f), "utf8");
  if (banned.test(txt)) leaked.push(f);
}
for (const p of ["data/v29/index.json", "data/v29/clusters.json", "data/source/golf_courses_all_v29.json"]) {
  const fp = path.join(dist, p);
  if (await exists(fp)) {
    const txt = await readFile(fp, "utf8");
    if (banned.test(txt)) leaked.push(p);
  }
}
ok(leaked.length === 0, `개인정보·내부경로 문자열 없음${leaked.length ? " — " + leaked.slice(0, 5).join(", ") : ""}`);

// 4-1) 예약 규칙 파싱·휴장 캘린더 데이터
const alerts = JSON.parse(await readFile(path.join(dist, "data/v29/alerts.json"), "utf8"));
ok(alerts.items?.length > 0, `alerts.json ${alerts.items?.length}건`);
ok(alerts.items.every((i) => i.id && typeof i.id === "string"), "alerts 항목에 구장 id");
const rules = JSON.parse(await readFile(path.join(dist, "data/v29/booking_rules.json"), "utf8"));
const ruleCount = Object.keys(rules.rules ?? {}).length;
ok(ruleCount > 300, `booking_rules.json ${ruleCount}곳`);
const parsedCancel = Object.values(rules.rules ?? {}).filter((r) => r.cancel?.free && Object.keys(r.cancel.free).length).length;
const parsedOpen = Object.values(rules.rules ?? {}).filter((r) => r.open?.rules?.length || r.open?.monthly?.length).length;
ok(parsedCancel > 250, `취소 마감 파싱 ${parsedCancel}곳`);
ok(parsedOpen > 250, `예약 오픈 파싱 ${parsedOpen}곳`);

// 5) 클러스터 (F020)
const clusters = JSON.parse(await readFile(path.join(dist, "data/v29/clusters.json"), "utf8")).clusters;
ok(clusters.length === 28, `clusters = ${clusters.length}개`);
const f020 = clusters.find((c) => c.id === "F020");
ok(!!f020 && f020.members.length === 2, "F020 = 익산컨트리클럽 + 상떼힐CC");
const ikexan = courses.filter((c) => c.cluster === "F020");
ok(ikexan.reduce((a, c) => a + (c.holes || 0), 0) === 24, `F020 합산 홀수 = ${ikexan.reduce((a, c) => a + (c.holes || 0), 0)} (24 기대)`);

// 6) 렌탈
const rental = JSON.parse(await readFile(path.join(dist, "data/v29/rental_providers.json"), "utf8"));
ok(rental.providers?.length === 8, `rental providers = ${rental.providers?.length} (8 기대)`);

// 8) 3단계 — 프리렌더·sitemap·OG·PWA·QA 대시보드
const robotsPath = path.join(dist, "robots.txt");
const robots = (await exists(robotsPath)) ? await readFile(robotsPath, "utf8") : "";
const sitemapPath = path.join(dist, "sitemap.xml");
ok(await exists(sitemapPath), "dist/sitemap.xml 존재");
const sitemap = (await exists(sitemapPath)) ? await readFile(sitemapPath, "utf8") : "";
const locs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
ok(/^<\?xml/.test(sitemap.trim()), "sitemap.xml XML 선언");
ok(locs.length === 541, `sitemap URL ${locs.length}개 (홈 + 540곳 = 541 기대)`);
ok(locs.filter((u) => /\/c\/kr-golf-\d{4}\/$/.test(u)).length === 540, "sitemap 에 구장 540곳 경로");
ok(new Set(locs).size === locs.length, "sitemap URL 중복 없음");
ok(locs.every((u) => u.startsWith("https://coursebrief.pages.dev")), "sitemap 은 https 절대 URL");

const cDir = path.join(dist, "c");
const cDirs = (await exists(cDir)) ? (await readdir(cDir, { withFileTypes: true })).filter((e) => e.isDirectory()) : [];
ok(cDirs.length === 540, `프리렌더 디렉터리 ${cDirs.length}개 (540 기대)`);
const prerenderMissing = [];
for (const dir of cDirs) {
  if (!(await exists(path.join(cDir, dir.name, "index.html")))) prerenderMissing.push(dir.name);
}
ok(prerenderMissing.length === 0, `프리렌더 index.html 누락 없음${prerenderMissing.length ? " — " + prerenderMissing.slice(0, 3).join(", ") : ""}`);

// 대표 3곳(첫·중간·끝)을 실제로 열어 메타·JSON-LD·정적 본문을 본다
const spot = [courses[0], courses[Math.floor(courses.length / 2)], courses[courses.length - 1]];
const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
for (const c of spot) {
  const page = await readFile(path.join(cDir, c.id, "index.html"), "utf8");
  const tag = (re) => page.match(re)?.[1] ?? "";
  const ogTitle = tag(/<meta property="og:title" content="([^"]*)">/);
  const ogImage = tag(/<meta property="og:image" content="([^"]*)">/);
  const canonical = tag(/<link rel="canonical" href="([^"]*)">/);
  ok(ogTitle.includes(c.name.replace(/&/g, "&amp;")), `${c.id} og:title 에 구장명`);
  ok(new RegExp(`<title>[^<]*${escRe(c.name)}`).test(page), `${c.id} <title> 에 구장명`);
  ok(ogImage === `https://coursebrief.pages.dev/og/${c.id}.png`, `${c.id} og:image 가 구장별 이미지`);
  ok(canonical === `https://coursebrief.pages.dev/c/${c.id}/`, `${c.id} canonical = 프리렌더 경로`);
  ok(page.includes('<base href="/">'), `${c.id} 루트 기준 <base>`);
  ok(page.includes(`history.replaceState(null,"","/#/c/${c.id}")`), `${c.id} SPA 해시 연결`);
  const ld = page.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)?.[1] ?? "";
  let ldOk = false;
  try {
    const parsed = JSON.parse(ld);
    ldOk = parsed["@type"] === "GolfCourse" && parsed.name === c.name && /^https:\/\//.test(parsed.url);
  } catch {
    ldOk = false;
  }
  ok(ldOk, `${c.id} JSON-LD GolfCourse`);
  ok(page.includes(c.name.replace(/&/g, "&amp;")), `${c.id} 정적 본문에 구장명`);
}
ok(!cDirs.some((d) => d.name.includes("undefined")), "프리렌더 파일명에 undefined 없음");

// OG 이미지·아이콘
const ogDir = path.join(dist, "og");
const ogFiles = (await exists(ogDir)) ? await readdir(ogDir) : [];
ok(ogFiles.length === 541, `OG 이미지 ${ogFiles.length}장 (cover + 540 기대)`);
ok(ogFiles.includes("cover.png"), "OG 기본 이미지 cover.png");
for (const f of ["cover.png", `${courses[0].id}.png`]) {
  const p = path.join(ogDir, f);
  if (await exists(p)) {
    const size = (await stat(p)).size;
    const buf = await readFile(p);
    const isPng = buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47;
    const w = buf.readUInt32BE(16);
    const h = buf.readUInt32BE(20);
    ok(isPng && w === 1200 && h === 630 && size < 300 * 1024, `og/${f} 1200×630 PNG ${(size / 1024).toFixed(0)}KB`);
  } else {
    errors.push(`og/${f} 없음`);
  }
}
const iconFiles = await readdir(path.join(dist, "icons"));
for (const f of ["icon-192.png", "icon-512.png", "maskable-512.png", "apple-touch-icon.png"]) {
  ok(iconFiles.includes(f), `icons/${f} 존재`);
}

// manifest
const manifestPath = path.join(dist, "manifest.webmanifest");
ok(await exists(manifestPath), "dist/manifest.webmanifest 존재");
let manifest = {};
try {
  manifest = JSON.parse(await readFile(manifestPath, "utf8"));
} catch {
  manifest = {};
}
ok(manifest.name?.includes("CourseBrief"), "manifest name");
ok(manifest.short_name === "코스브리프", "manifest short_name");
ok(manifest.theme_color === "#3182f6" && manifest.background_color === "#f2f4f6", "manifest 테마·배경색(#3182f6·#f2f4f6)");
ok(manifest.display === "standalone" && manifest.start_url === "/", "manifest standalone · start_url /");
ok(Array.isArray(manifest.icons) && manifest.icons.length >= 3, "manifest 아이콘 3종");
ok((manifest.icons ?? []).some((i) => i.purpose === "maskable"), "manifest maskable 아이콘");

// service worker
const swPath = path.join(dist, "sw.js");
ok(await exists(swPath), "dist/sw.js 존재");
const sw = (await exists(swPath)) ? await readFile(swPath, "utf8") : "";
ok(/const VERSION = "\d{8}-[0-9a-f]+"/.test(sw), "sw.js 캐시 버전(날짜+해시)");
ok(sw.includes(`/assets/${hashedJs[0]}`) && sw.includes(`/assets/${hashedCss[0]}`), "sw.js 가 해시 번들·스타일 프리캐시");
ok(sw.includes('"/data/v29/index.json"'), "sw.js 가 index.json 프리캐시");
ok(sw.includes("SKIP_WAITING") && sw.includes("caches.delete"), "sw.js 업데이트·옛 캐시 정리 경로");
ok(sw.includes("dataResponse"), "sw.js 데이터 캐시 전략(백그라운드 갱신)");

// HTML·번들 연결
ok(html.includes('rel="manifest" href="manifest.webmanifest"'), "index.html manifest 링크");
ok(html.includes('id="net-banner"') && html.includes('id="update-banner"'), "index.html 오프라인·업데이트 배너");
ok(html.includes("apple-touch-icon"), "index.html apple-touch-icon");
ok(html.includes('href="#/report"'), "index.html 제보 링크");
ok(html.includes('href="#/admin-qa"'), "index.html 관리자 QA 링크");
ok(robots.includes("Sitemap:"), "robots.txt 에 sitemap");
ok(/\/sw\.js[\s\S]*?Cache-Control: no-cache/.test(headers), "_headers: sw.js no-cache");
ok(headers.includes("/c/*"), "_headers: 프리렌더 /c/* 캐시 규칙");
ok(headers.includes("application/manifest+json"), "_headers: manifest Content-Type");
ok(bundle.includes("serviceWorker") && bundle.includes("SKIP_WAITING"), "app.js 에 SW 등록·업데이트 처리");
ok(bundle.includes("위치 · 교통") || bundle.includes("위치·교통"), "app.js 에 위치·교통 영역");
ok(bundle.includes("admin-qa") && bundle.includes("qa.json"), "app.js 에 QA 대시보드 경로");
ok(bundle.includes("issues/new?title="), "app.js 에 GitHub 이슈 제보 연결");

// QA 인덱스
const qaPath = path.join(dist, "data/v29/qa.json");
ok(await exists(qaPath), "dist/data/v29/qa.json 존재");
if (await exists(qaPath)) {
  const qa = JSON.parse(await readFile(qaPath, "utf8"));
  ok(qa.rows?.length === 540, `qa.json ${qa.rows?.length}행 (540 기대)`);
  const ids = new Set(qa.rows.map((r) => r.id));
  ok(ids.size === 540 && courses.every((c) => ids.has(c.id)), "qa.json 구장 id = index id");
  ok(qa.rows.every((r) => r.cov && Object.keys(r.cov).length === 7), "qa.json 모든 행에 7개 영역 채움률");
  ok(qa.rows.every((r) => typeof r.avg === "number" && r.avg >= 0 && r.avg <= 1), "qa.json 평균 충실도 0~1");
  ok(qa.rows.filter((r) => !r.detail).length === 25, `qa.json 요약-만 구장 ${qa.rows.filter((r) => !r.detail).length}곳 (25 기대)`);
  const qaSize = (await stat(qaPath)).size;
  ok(qaSize < 300 * 1024, `qa.json ${(qaSize / 1024).toFixed(1)}KB < 300KB`);
}

// 9) ES 산출물
const bulk = path.join(root, "elasticsearch", "bulk.ndjson");
if (await exists(bulk)) {
  const lines = (await readFile(bulk, "utf8")).trim().split("\n");
  ok(lines.length === 540 * 2, `bulk.ndjson = ${lines.length} lines (1080 기대)`);
  JSON.parse(await readFile(path.join(root, "elasticsearch", "mapping.json"), "utf8"));
  ok(true, "mapping.json 파싱");
} else {
  errors.push("elasticsearch/bulk.ndjson 없음 (npm run es:bulk)");
}

// 10) 4단계 — L1 다국어 · L2 그린피 추이 · L3 슬로프 · L4 공개 API·임베드

// L1 — 사전 자체 검사(키·언어 3개·자리표시자)
const i18nSrc = await readFile(path.join(root, "web/assets/i18n.ts"), "utf8");
const dictStart = i18nSrc.indexOf("const DICT: Record<string, Tuple> = {");
const dictEnd = i18nSrc.indexOf("\n};", dictStart);
const dictBlock = dictStart >= 0 && dictEnd > dictStart ? i18nSrc.slice(dictStart, dictEnd) : "";
const dictEntries = (() => {
  // 배열 끝(`]`)을 찾을 때 문자열 안의 `]` 는 건너뛴다(ICS 제목 등 대괄호 값이 있다)
  const bodyOf = (openIdx) => {
    let inStr = false;
    let esc = false;
    for (let i = openIdx + 1; i < dictBlock.length; i += 1) {
      const ch = dictBlock[i];
      if (inStr) {
        if (esc) esc = false;
        else if (ch === "\\") esc = true;
        else if (ch === '"') inStr = false;
      } else if (ch === '"') inStr = true;
      else if (ch === "]") return dictBlock.slice(openIdx + 1, i);
    }
    return "";
  };
  const out = [];
  const re = /"([a-zA-Z0-9_.]+)":\s*\[/g;
  let m;
  while ((m = re.exec(dictBlock)) !== null) {
    const open = dictBlock.indexOf("[", m.index);
    const body = bodyOf(open);
    out.push({ key: m[1], values: [...body.matchAll(/"((?:[^"\\]|\\.)*)"/g)].map((x) => x[1]) });
  }
  return out;
})();
ok(dictEntries.length >= 300, `i18n 사전 ${dictEntries.length}개 키`);
const badEntries = dictEntries.filter((e) => e.values.length !== 3 || e.values.some((v) => !v.trim()));
ok(badEntries.length === 0, `i18n 모든 키가 ko·en·ja 3개 값${badEntries.length ? " — " + badEntries.slice(0, 3).map((e) => e.key).join(", ") : ""}`);
const holderMismatch = dictEntries.filter((e) => {
  const h = e.values.map((v) => [...v.matchAll(/\{(\w+)\}/g)].map((x) => x[1]).sort().join(","));
  return new Set(h).size > 1;
});
ok(holderMismatch.length === 0, `i18n 자리표시자가 언어마다 같음${holderMismatch.length ? " — " + holderMismatch.slice(0, 3).map((e) => e.key).join(", ") : ""}`);
ok(bundle.includes("coursebrief-lang"), "app.js 에 언어 저장 키(coursebrief-lang)");
ok(html.includes('data-lang-choice="ko"') && html.includes('data-lang-choice="ja"'), "index.html KO/EN/JA 전환 메뉴");
ok(html.includes('data-i18n="nav.courses"'), "index.html 내비게이션 다국어 키");
// 번역이 실제로 실려 있는지(영어·일본어 대표 문구)
ok(bundle.includes("Courses") && bundle.includes("ゴルフ場"), "app.js 에 en·ja 사전 포함");

// L2 — 그린피 추이
const historyPath = path.join(dist, "data/v29/price_history.json");
ok(await exists(historyPath), "dist/data/v29/price_history.json 존재");
if (await exists(historyPath)) {
  const hist = JSON.parse(await readFile(historyPath, "utf8"));
  ok(hist.dataset?.schema === "coursebrief/price-history-1", "price_history 스키마");
  ok(hist.dataset?.rule === "value-change-only", "price_history 규칙(값이 바뀐 날만)");
  const entries = Object.values(hist.courses ?? {});
  ok(entries.length > 400, `price_history 구장 ${entries.length}곳`);
  ok(entries.every((arr) => Array.isArray(arr) && arr.length >= 1 && arr[0].date), "price_history 구장별 최소 1개 스냅샷");
  ok(entries.every((arr) => arr.every((p) => typeof p.weekday === "number" || typeof p.weekend === "number")), "price_history 요금 값 존재");
  ok(entries.every((arr) => new Set(arr.map((p) => p.date)).size === arr.length), "price_history 날짜 중복 없음");
}
ok(bundle.includes("price_history.json"), "app.js 가 price_history.json 을 읽음");
ok(bundle.includes("history.title") || bundle.includes("그린피 추이"), "app.js 에 그린피 추이 블록");

// L3 — KGA 슬로프 정렬
const withSlope = courses.filter((c) => typeof c.slope?.value === "number");
ok(withSlope.length >= 100, `index slope 보유 ${withSlope.length}곳`);
ok(withSlope.every((c) => c.slope.value >= 40 && c.slope.value <= 160), "slope 값 범위 40~160");
ok(withSlope.every((c) => typeof c.slope.tee === "string" && c.slope.combos >= 1), "slope 에 tee·combos 동봉");
ok(
  courses.filter((c) => Object.hasOwn(c, "slope")).every((c) => c.slope && typeof c.slope.value === "number"),
  "slope 필드가 있는 구장은 모두 값이 있음(빈 객체 없음)",
);
ok(index.dataset?.fields?.slope, "index.dataset.fields.slope 자기 문서화");

// L4 — 공개 API
ok(headerIn("/api/v1/*", "Access-Control-Allow-Origin").includes("*"), "_headers: /api/v1/* CORS 허용");
const apiPath = path.join(dist, "api/v1/courses.json");
ok(await exists(apiPath), "dist/api/v1/courses.json 존재");
if (await exists(apiPath)) {
  const api = JSON.parse(await readFile(apiPath, "utf8"));
  ok(api.courses?.length === 540, `api courses ${api.courses?.length}곳`);
  ok(api.dataset?.schema === "coursebrief/api-1", "api 스키마 표기");
  ok(api.courses[0]?.links?.detail?.startsWith("https://"), "api 레코드에 상세 링크");
  const one = JSON.parse(await readFile(path.join(dist, "api/v1/courses", `${courses[0].id}.json`), "utf8"));
  ok(one.course?.id === courses[0].id && one.course?.links?.page?.includes("/c/"), "api 구장별 JSON 구조");
}
ok(headerIn("/embed/*", "X-Frame-Options").startsWith("!"), "_headers: /embed/* 는 X-Frame-Options 해제(프레임 허용)");
ok(headerIn("/embed/*", "Content-Security-Policy").includes("frame-ancestors *"), "_headers: /embed/* frame-ancestors *");
const embedDir = path.join(dist, "embed");
const embedDirs = (await exists(embedDir)) ? (await readdir(embedDir, { withFileTypes: true })).filter((e) => e.isDirectory()) : [];
ok(embedDirs.length === 540, `임베드 페이지 ${embedDirs.length}개 (540 기대)`);
const embedPage = (await exists(path.join(embedDir, courses[0].id, "index.html")))
  ? await readFile(path.join(embedDir, courses[0].id, "index.html"), "utf8")
  : "";
ok(embedPage.includes('name="robots" content="noindex"'), "임베드 페이지 noindex");
ok(embedPage.includes(courses[0].name.replace(/&/g, "&amp;")), "임베드 페이지에 구장명");
ok(!/<script/i.test(embedPage), "임베드 페이지에 스크립트 없음(경량)");
ok(embedPage.length < 6 * 1024, `임베드 페이지 ${(embedPage.length / 1024).toFixed(1)}KB < 6KB`);
ok(bundle.includes("#/embed") || bundle.includes("/embed/"), "app.js 에 임베드 경로(미리보기)");
ok(bundle.includes("embedSnippet") || bundle.includes("iframe"), "app.js 에 임베드 코드 생성");
ok(!locs.some((u) => u.includes("/embed/")), "sitemap 에 임베드 페이지 없음(noindex)");

// 12) 관측최저가 시세 이력(data/v29/market_price_history — dist 에는 넣지 않는 분석용 원본)
//   정정한 구장의 과거 기록 모순(오귀속 잔존 · 오늘 기록과 상세 불일치)을 배포 전에 걸러 낸다.
const mhDir = path.join(root, "data/v29/market_price_history");
const mhFiles = (await readdir(mhDir)).filter((f) => /^\d{4}-\d{2}\.json$/.test(f)).sort();
ok(mhFiles.length >= 2, `market_price_history 월별 파일 ${mhFiles.length}개`);
const mhDays = {};
let mhSchemaBad = 0;
let mhCountsBad = 0;
for (const f of mhFiles) {
  const doc = JSON.parse(await readFile(path.join(mhDir, f), "utf8"));
  if (doc.dataset?.schema !== "coursebrief/market-price-history-1") mhSchemaBad++;
  const d = doc.days ?? {};
  const byDay = Object.fromEntries(Object.entries(d).map(([day, v]) => [day, Object.keys(v).length]));
  const recCount = Object.values(byDay).reduce((a, b) => a + b, 0);
  const cids = new Set(Object.values(d).flatMap((v) => Object.keys(v)));
  const c = doc.dataset?.counts ?? {};
  const byDaySame =
    Object.keys(byDay).length === Object.keys(c.by_day ?? {}).length &&
    Object.entries(byDay).every(([k, v]) => c.by_day?.[k] === v);
  if (c.records !== recCount || c.days !== Object.keys(d).length || c.courses !== cids.size || !byDaySame) mhCountsBad++;
  Object.assign(mhDays, d);
}
ok(mhSchemaBad === 0, "market_price_history 스키마");
ok(mhCountsBad === 0, "market_price_history counts(일·구장·건수) 실제와 일치");

let mhBadRec = 0;
for (const recs of Object.values(mhDays)) {
  for (const r of Object.values(recs)) {
    const w = r.weekday, e = r.weekend;
    if (w == null && e == null) mhBadRec++;
    else if ([w, e].some((v) => v != null && !(typeof v === "number" && v > 0))) mhBadRec++;
    if (typeof r.checked_at !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(r.checked_at)) mhBadRec++;
  }
}
ok(mhBadRec === 0, `market_price_history 레코드 값 정상(0원·양쪽 null·확인일 형식 위반 ${mhBadRec}건)`);

// 오늘(최신일) 기록은 현재 상세 fee.market 과 1:1 이어야 한다.
const mhDates = Object.keys(mhDays).sort();
const mhLatest = mhDates[mhDates.length - 1];
let mhNowMiss = 0;
let mhNowDiff = 0;
let mhSeen = 0;
for (const f of files) {
  const obj = JSON.parse(await readFile(path.join(dir, f), "utf8"));
  const m = obj.fee?.market ?? {};
  const priced = m.weekday_min != null || m.weekend_min != null;
  const rec = mhDays[mhLatest]?.[obj.course_id];
  if (!priced) continue;
  if (!rec) { mhNowMiss++; continue; }
  mhSeen++;
  const checked = m.checked_at ?? obj.fee?.checked_at ?? null;
  if ((rec.weekday ?? null) !== (m.weekday_min ?? null) || (rec.weekend ?? null) !== (m.weekend_min ?? null) ||
      (rec.source ?? null) !== (m.source ?? null) || (rec.checked_at ?? null) !== checked) mhNowDiff++;
}
if (Object.keys(mhDays[mhLatest] ?? {}).length !== mhSeen) mhNowDiff++; // 값 없는 구장이 오늘 기록에 남은 경우
ok(mhNowMiss === 0, `시세 이력 최신일(${mhLatest})에 관측값 있는 구장 모두 기록 (누락 ${mhNowMiss}건)`);
ok(mhNowDiff === 0, `시세 이력 최신일(${mhLatest})이 현재 상세 fee.market 과 일치 (불일치 ${mhNowDiff}건)`);

// 정정(제외) 목록 — 오귀속으로 빼낸 (구장·날짜) 기록이 다시 들어오지 않았는지.
const corrPath = path.join(mhDir, "corrections.json");
let corrOk = await exists(corrPath);
let corrRows = 0;
const corrigenda = [];
if (corrOk) {
  const corr = JSON.parse(await readFile(corrPath, "utf8"));
  corrOk = corr.dataset?.schema === "coursebrief/market-history-corrections-1" && Array.isArray(corr.removed);
  if (corrOk) {
    for (const row of corr.removed) {
      corrRows += Array.isArray(row.dates) ? row.dates.length : 0;
      for (const day of row.dates ?? []) if (mhDays[day]?.[row.course_id]) corrigenda.push(`${row.course_id}@${day}`);
    }
  }
}
ok(corrOk && corrRows >= 55, `market_price_history 정정 목록(corrections.json) ${corrRows}건 로드`);
ok(corrigenda.length === 0, `정정(제외)한 오귀속 기록이 이력에 다시 없음${corrigenda.length ? " — " + corrigenda.slice(0, 5).join(", ") : ""}`);

// 13) 카트비 청구 단위 — 계산기·목록 총액 정렬·비교표·준비 카드가 같은 함수를 쓴다
//   공용 함수(shared/pricing.ts)를 esbuild 로 즉석 번들해 실제 코드를 그대로 시험한다.
const { build: esbuildBuild } = await import("esbuild");
const pricingBundle = await esbuildBuild({
  entryPoints: [path.join(root, "shared/pricing.ts")],
  bundle: true,
  format: "esm",
  platform: "node",
  write: false,
  logLevel: "silent",
});
const pricing = await import(`data:text/javascript;base64,${Buffer.from(pricingBundle.outputFiles[0].text).toString("base64")}`);
const { cartCost, teamTotal, normalizeCartUnit } = pricing;
ok(cartCost(20000, "per_person", 4) === 80000, "카트비 1인당 20,000원 × 4인 = 80,000원");
ok(cartCost(20000, "per_team", 4) === 20000, "카트비 팀당 20,000원 = 20,000원(1회)");
ok(cartCost(20000, "included", 4) === 0, "카트비 그린피 포함 = 0원");
ok(cartCost(20000, "unknown", 4) === null, "카트비 단위 미확인 = 합계 제외(null)");
ok(normalizeCartUnit(undefined) === "unknown" && normalizeCartUnit("per_team") === "per_team", "카트 단위 정규화(없으면 미확인)");
ok(teamTotal({ greenPerPerson: 100000, players: 4, cart: 60000, cartUnit: "per_team" }).total === 460000, "팀당 카트비 4인 총액 = 그린피×4 + 60,000");
ok(teamTotal({ greenPerPerson: 100000, players: 4, cart: 60000, cartUnit: "included" }).total === 400000, "그린피 포함 카트비는 두 번 더하지 않음");
const unkRes = teamTotal({ greenPerPerson: 100000, players: 4, cart: 60000, cartUnit: "unknown" });
ok(unkRes.total === 400000 && unkRes.cartUnitUnknown === true, "단위 미확인 카트비는 합계에서 빼고 플래그를 남김");

const cartDetailById = new Map();
for (const f of files) {
  const obj = JSON.parse(await readFile(path.join(dir, f), "utf8"));
  cartDetailById.set(obj.course_id, obj);
}
const totalOf = (cid, day) => {
  const o = cartDetailById.get(cid);
  if (!o) return null;
  const fee = o.fee || {};
  return teamTotal({
    greenPerPerson: fee[day],
    players: 4,
    cart: typeof fee.cart?.value === "number" ? fee.cart.value : null,
    cartUnit: fee.cart?.unit,
    caddie: typeof fee.caddie?.value === "number" ? fee.caddie.value : null,
    caddieNone: fee.caddie?.none === true,
  });
};
const d101 = cartDetailById.get("kr-golf-0101");
ok(d101?.fee?.cart?.unit === "per_person", "kr-golf-0101 카트비 단위 = per_person(공식 요금표 1인당 20,000원)");
const t101 = totalOf("kr-golf-0101", "weekday");
ok(t101?.total === 870000, `kr-golf-0101 18홀·4인·카트·캐디 주중 = ${t101?.total?.toLocaleString("ko-KR")}원 (870,000원 기대)`);
ok(totalOf("kr-golf-0101", "weekend")?.total === 950000, "kr-golf-0101 주말 4인 총액 = 950,000원 (180,000×4 + 20,000×4 + 150,000)");
ok(cartDetailById.get("kr-golf-0011")?.fee?.cart?.unit === "per_person", "kr-golf-0011 나주힐스 카트비 단위 = per_person(1인당 15,000원)");
ok(totalOf("kr-golf-0011", "weekday")?.total === 280000, `kr-golf-0011 주중 = ${totalOf("kr-golf-0011", "weekday")?.total?.toLocaleString("ko-KR")}원 (55,000×4 + 15,000×4 = 280,000원)`);
ok(totalOf("kr-golf-0011", "weekend")?.total === 400000, "kr-golf-0011 주말·공휴일 = 400,000원 (85,000×4 + 15,000×4)");
ok(cartDetailById.get("kr-golf-0243")?.fee?.cart?.unit === "per_person", "kr-golf-0243 에콜리안제천 카트비 단위 = per_person(5,000원/인)");
ok(totalOf("kr-golf-0243", "weekday")?.total === 180000, `kr-golf-0243 주중 9홀 = ${totalOf("kr-golf-0243", "weekday")?.total?.toLocaleString("ko-KR")}원 (40,000×4 + 5,000×4 = 180,000원)`);
ok(totalOf("kr-golf-0243", "weekend")?.total === 220000, "kr-golf-0243 주말 9홀 = 220,000원 (50,000×4 + 5,000×4)");
const teamC = cartDetailById.get("kr-golf-0007");
const teamRes = teamC ? teamTotal({ greenPerPerson: teamC.fee.weekday, players: 4, cart: teamC.fee.cart.value, cartUnit: teamC.fee.cart.unit }) : null;
ok(teamC?.fee?.cart?.unit === "per_team" && teamRes?.cartAmount === teamC?.fee?.cart?.value, "팀당 카트비 구장(kr-golf-0007)은 카트 1회만 더함");
const inclC = cartDetailById.get("kr-golf-0016");
ok(inclC?.fee?.cart?.unit === "included" && totalOf("kr-golf-0016", "weekday")?.total === inclC.fee.weekday * 4, "그린피 포함 구장(kr-golf-0016)은 카트비를 더하지 않음");
const unkC = cartDetailById.get("kr-golf-0365");
ok(unkC?.fee?.cart?.unit === "unknown" && totalOf("kr-golf-0365", "weekday")?.cartUnitUnknown === true, "미확인 구장(kr-golf-0365)은 단위 미확인으로 합계에서 제외");

// 540곳 전수 — 상세 fee.cart.unit 값이 유효하고 index cart_unit 과 일치하는가
const CART_UNIT_SET = new Set(["per_person", "per_team", "included", "unknown"]);
const unitCounts = { per_person: 0, per_team: 0, included: 0, unknown: 0 };
let badCartUnit = 0;
let cartUnitMismatch = 0;
for (const f of files) {
  const obj = cartDetailById.get(f.replace(/\.json$/, ""));
  if (!obj) { badCartUnit++; continue; }
  const c = obj.fee?.cart;
  const unit = c?.unit;
  if (c && !CART_UNIT_SET.has(unit)) badCartUnit++;
  if (unit && CART_UNIT_SET.has(unit)) unitCounts[unit]++;
  const rec = indexById.get(obj.course_id);
  const want = unit && CART_UNIT_SET.has(unit) ? unit : "unknown";
  if (!rec || rec.cart_unit !== want) cartUnitMismatch++;
}
ok(badCartUnit === 0, `540곳 fee.cart.unit 값 유효(오류 ${badCartUnit}건)`);
ok(cartUnitMismatch === 0, `index cart_unit = 상세 fee.cart.unit(없으면 unknown) (불일치 ${cartUnitMismatch}건)`);
ok(courses.every((c) => CART_UNIT_SET.has(c.cart_unit)), "index 모든 구장에 cart_unit 존재");
ok(unitCounts.per_person === 13 && unitCounts.per_team === 450 && unitCounts.included === 6, `카트비 단위 분류 per_person ${unitCounts.per_person} · per_team ${unitCounts.per_team} · included ${unitCounts.included} (상세 기준)`);

// 화면 4곳이 같은 함수를 쓰는가 — 계산기·목록 총액 정렬·비교표·준비 카드
const costSrc = await readFile(path.join(root, "web/assets/cost.ts"), "utf8");
const appSrc = await readFile(path.join(root, "web/assets/app.ts"), "utf8");
const prepSrc = await readFile(path.join(root, "web/assets/prep.ts"), "utf8");
ok(/shared\/pricing\.js/.test(costSrc) && /cartCost\(/.test(costSrc), "계산기(cost.ts)가 공용 카트 단위 함수(cartCost)를 사용");
ok((appSrc.match(/teamTotal\(/g) || []).length >= 2, "목록 총액 정렬(totalFour)·비교표(compareColumn)가 공용 teamTotal 을 사용");
ok(/shared\/pricing\.js/.test(prepSrc) && /teamTotal\(/.test(prepSrc), "준비 카드(prep.ts)가 공용 teamTotal 을 사용");
ok(bundle.includes("per_person") && bundle.includes("included") && bundle.includes("cart_unit"), "app.js 번들에 카트비 단위 규칙(cart_unit) 포함");

// 14) 다국어 요금 단위 누락 검사 — KO에 단위가 있는데 EN/JP에 빠졌는가(540곳 전수)
{
  const AMT = /[0-9][0-9,]*\s*(?:원|만)/;
  const KO_PERSON = /1인당|인당|1인\s*기준|1인\s*요금|1인\s*정상가|1인\s*금액|인별|\(1인\)|1인분/;
  const KO_TEAM = /팀당|1팀\s*기준|팀\s*기준|팀\s*단위|대당|1대당|\/팀|\/대/;
  const EN_PERSON = /per[ -]?(?:person|player)|a person|each player|one player|per head|\/\s?person|\/player|per non-member|per guest|extra each|\beach\b/i;
  const EN_TEAM = /per[ -]?team|a team|1 team|team of|per[ -]?(?:cart|vehicle|unit)|\/\s?(?:team|cart|vehicle|unit)|per 4|four-player|4-player|\bteam\b|\beach\b/i;
  const JA_PERSON = /1人あたり|1名あたり|1人当たり|1名当たり|1人につき|1名につき|1人料金|1名料金|1人分|1名分|1人基準|1名基準|お一人|あたり|1人[0-9]|1名[0-9]|1名で|1人で|1人・|1名・/;
  const JA_TEAM = /1組|組あたり|／組|\/組|チーム|1台|台あたり|／台|\/台|組）|組\)|（組|\(組/;
  const lookup = (base, path) => {
    let cur = base;
    for (const key of path) {
      if (Array.isArray(cur) && typeof key === "number") cur = cur[key];
      else if (cur && typeof cur === "object" && key in cur) cur = cur[key];
      else return undefined;
    }
    return cur;
  };
  const leaves = (node, path = []) => {
    const out = [];
    for (const [k, v] of Object.entries(node || {})) {
      const p = [...path, Array.isArray(node) ? Number(k) : k];
      if (v && typeof v === "object") out.push(...leaves(v, p));
      else if (typeof v === "string") out.push([p, v]);
    }
    return out;
  };
  const missingUnit = [];
  for (const [cid, obj] of cartDetailById) {
    const en = obj.i18n?.en || {};
    const jp = obj.i18n?.jp || {};
    for (const [path, enVal] of leaves(en)) {
      const koVal = lookup(obj, path);
      const jpVal = lookup(jp, path);
      if (typeof koVal !== "string" || typeof jpVal !== "string" || !enVal.trim()) continue;
      for (const seg of koVal.split(/\n|•/)) {
        if (!AMT.test(seg)) continue;
        if (KO_PERSON.test(seg) && (!EN_PERSON.test(enVal) || !JA_PERSON.test(jpVal))) {
          missingUnit.push(`${cid} ${path.join(".")} (1인당)`);
          break;
        }
        if (KO_TEAM.test(seg) && (!EN_TEAM.test(enVal) || !JA_TEAM.test(jpVal))) {
          missingUnit.push(`${cid} ${path.join(".")} (팀당)`);
          break;
        }
      }
    }
  }
  ok(missingUnit.length === 0, `KO/EN/JP 요금 단위 대응 누락 없음(540곳 전수)${missingUnit.length ? " — " + missingUnit.slice(0, 5).join(", ") : ""}`);

  // "4인 기준"만 적고 1인당임을 밝히지 않은 그린피 안내(이슈 1과 같은 유형) — 540곳 전수
  const AMBIG = /4인\s*기준|3~4인|4인\s*[,)]|\(4인\)|4인\s*내장/;
  const UNIT_WORD = /1인당|1인\s*기준|1인\s*요금|1인\s*적용|1인·|per\s?(?:player|person)|1人あたり|1名あたり|1人当たり|1名当たり|팀당|\/팀|대당/;
  const TEAM_CTX = /팀|카트|캐디|패키지|객실|숙박|할인|내장.*필수|필수.*내장/;
  const ambiguous = [];
  for (const [cid, obj] of cartDetailById) {
    for (const key of ["fee", "briefing"]) {
      for (const [path, val] of leaves(obj[key])) {
        if (path[path.length - 1] === "evidence" || path.includes("cart") || path.includes("caddie")) continue;
        for (const seg of val.split(/\n|•/)) {
          if (!AMT.test(seg) || !AMBIG.test(seg) || UNIT_WORD.test(seg) || TEAM_CTX.test(seg)) continue;
          ambiguous.push(`${cid} ${key}.${path.join(".")}`);
        }
      }
    }
  }
  ok(ambiguous.length === 0, `"N인 기준"만 적고 1인당을 밝히지 않은 그린피 안내 없음${ambiguous.length ? " — " + ambiguous.slice(0, 5).join(", ") : ""}`);

  // 이슈 1 회귀 — kr-golf-0011 1월 안내(공지 3730: 4인 내장시 카트비 포함 60,000원·1인 요금)
  const d11 = cartDetailById.get("kr-golf-0011");
  const noticeKo = d11?.briefing?.recent_notice_text || "";
  const noticeEn = d11?.i18n?.en?.briefing?.recent_notice_text || "";
  const noticeJa = d11?.i18n?.jp?.briefing?.recent_notice_text || "";
  ok(noticeKo.includes("1인당") && noticeKo.includes("60,000원") && noticeKo.includes("80,000원"), "kr-golf-0011 1월 공지 안내 KO에 1인당·금액 명시");
  ok(/per-player rate/i.test(noticeEn) && noticeEn.includes("KRW 60,000") && noticeEn.includes("KRW 80,000"), "kr-golf-0011 1월 공지 안내 EN에 per-player rate 명시");
  ok(noticeJa.includes("1人あたり") && noticeJa.includes("60,000ウォン") && noticeJa.includes("80,000ウォン"), "kr-golf-0011 1월 공지 안내 JP(ja)에 1人あたり 명시");
  const noteKo = d11?.fee?.note || "";
  const noteEn = d11?.i18n?.en?.fee?.note || "";
  const noteJa = d11?.i18n?.jp?.fee?.note || "";
  ok(noteKo.includes("1인당") && /per-player rate/i.test(noteEn) && noteJa.includes("1人あたり"), "kr-golf-0011 요금 설명 KO/EN/JP에 1인당 단위 명시");
  ok(!/a four-player round is/i.test(noticeEn) && !/4人基準で平日60,000/.test(noticeJa), "kr-golf-0011 4인 전체 금액으로 읽히는 옛 문구 없음");
}

// 11) 결과
console.log(notes.map((n) => `  ✓ ${n}`).join("\n"));
if (errors.length) {
  console.error("\n검증 실패:\n" + errors.map((e) => `  ✗ ${e}`).join("\n"));
  process.exit(1);
}
console.log(`\n검증 통과 — ${notes.length}개 항목`);
