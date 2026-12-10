# course-brief Constitution

## Core Principles

### I. Verified Values Only
Every value carries its source and confirmation time. Unconfirmed values stay `null` and appear only as 미확인 in admin mode. "No information" is never interpreted as "none"; public screens show only confirmed values.

### II. Shared JSON Data
The static web (Cloudflare Pages) and the React Native app use the same `data/v29/` JSON: a 540-course lightweight index plus per-course detail files. Types in `shared/types/` are shared by both.

### III. Static Site, Zero Backend
TypeScript source bundled with esbuild, zero runtime dependencies, served as a static site. There is no backend: error reports open a prefilled GitHub issue page, and the admin password is stored only as a SHA-256 hash.

### IV. Freshness (90 Days)
Fees and notices older than 90 days are flagged `90일+` and "재확인 권장" on cards and detail pages.

### V. Search by Contract
Browser static search is the default (Korean chosung, partial match, multi-token AND, filters). Elasticsearch (nori) is an optional adapter behind the `SearchAdapter` contract in `shared/types/search.ts`, never a hard dependency.

### VI. Sources Stay in Admin Mode
Sources, evidence text, coverage, and schema render only in admin mode. Public screens show only the update date (`YYYY.MM.DD`).

## Additional Constraints

The data pipeline is Python (`npm run data:build`, `data:check`); the site build is `npm run check` (build + verify). Per-course prerendered pages (`/c/{id}/`) carry og tags, canonical, and JSON-LD (`GolfCourse`), with `sitemap.xml` and `robots.txt`. The PWA caches the app shell and recent course JSON with the build version in the cache name.

## Development Workflow

Muse/Pickle handle idea, MVP, and handover; on PC, agy develops, Claude verifies, and Codex assists — roles are preferences, not fixed assignments. Sessions start with `git fetch` and `git pull --ff-only` on the default branch; the PC and outside never work on the same branch at once. Commits are Conventional Commits in Korean imperative, with the body explaining why and the footer carrying the spec path. The lightweight track is the default; the full pipeline is for big features only.

## Governance

This constitution supersedes all other practices in this repository. Amendments require documentation and a `BREAKING CHANGE:` footer in the commit. All PRs and reviews must verify compliance; complexity must be justified. Runtime guidance lives in `CLAUDE.md` and `docs/agents.md`.

**Version**: 1.0.0 | **Ratified**: 2026-12-10 | **Last Amended**: 2026-12-10
