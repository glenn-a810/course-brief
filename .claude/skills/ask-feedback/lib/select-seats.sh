#!/bin/sh
# 좌석 명부 해석 헬퍼 — ask-feedback 전용.
# 사용법: select-seats.sh [default|fast|max]   (기본값 default)
# 표준출력: 좌석 한 줄씩 "sN|CLI|모델|effort" — SKILL.md 표준 호출 패턴의 SEATS 형식 그대로.
# 표준오류: 어느 명부를 썼는지, 무엇이 제외됐는지. 리포트 「명부」 줄에 그대로 옮긴다.
# 종료코드: 0 정상 / 1 명부·프리셋 오류 / 2 전 좌석이 제외돼 남은 좌석 없음.
#
# 명부 해석 순서 (먼저 찾은 것 하나만 쓴다. 병합하지 않는다):
#   1. $ASK_FEEDBACK_SEATS               (파일 경로. 지정됐는데 없으면 오류)
#   2. <저장소>/.claude/skills/ask-feedback/seats.json
#   3. <저장소>/skills/ask-feedback/seats.json   (스킬을 skills/ 에 두는 저장소 배치용)
#   4. ~/.claude/ask-feedback/seats.json
#   5. 내장 시드 (아래 SEED)
# 어느 경로를 타든 DENY 는 항상 적용된다 — 명부에 적어도 제외된다 (소유자 결정).
# 명부에 "agy_allow"(glob 목록)가 있으면 그 밖의 agy 모델은 빠진다 — 저장소별 허용 목록.
#
# 쿼터 대체: agy 좌석은 agy-quota.sh 로 풀 잔량을 보고, 바닥났거나 agy models 목록에 없는 모델이면
# 같은 공급자·허용 범위 안의 잔량 있는 모델로 바꾼다 (모델 호출 없음). 바꾼 것·못 바꿔 뺀 것은 표준오류 「명부」 줄에 적는다.
# 처음 보는 agy 모델(명부·DENY·허용 목록에 없고 본 목록에도 없는 것)은 「새 모델」로 한 번 알리고 본 목록에 적는다.
#   본 목록: $ASK_FEEDBACK_SEEN 또는 ~/.claude/ask-feedback/agy-models-seen.txt (장부 옆). 없으면 첫 실행에 알림 없이 만든다.
#   좌석에 쓰려면 소유자 결정 후 명부에 넣는다.
# ASK_FEEDBACK_NO_QUOTA=1 이면 쿼터 대체·새 모델 알림을 건너뛴다.
set -eu

PRESET=${1:-default}
REPO=$(git rev-parse --show-toplevel 2>/dev/null || pwd)

LIB=$(cd "$(dirname "$0")" && pwd)

PRESET="$PRESET" REPO="$REPO" LIB="$LIB" python3 - <<'PY'
import fnmatch, json, os, subprocess, sys

preset, repo = os.environ["PRESET"], os.environ["REPO"]

# 소유자 결정으로 어느 명부에서도 배제되는 모델. 명부의 "deny" 는 여기에 더해진다.
DENY = [
    "gpt-oss-120b-medium",      # 2026-09-15 소유자: 피드백 대부분 기각 — 효용 부족
    "claude-sonnet-4-6",        # 2026-09-15 소유자: 위와 같음 (agy 의 sonnet. claude CLI 의 `sonnet` 별칭과 다른 모델이다)
    "gemini-3.1-pro-*",         # 2026-09-11 소유자: 품질·효용 부족
    "gemini:pro",               # 위 모델로 라우팅되는 별칭
    "claude-opus-4-6-thinking", # 480초 초과로 좌석 부적합
    "gemma-4-*",                # ModelNotFoundError
]

# 명부 파일이 없을 때 쓰는 내장 시드. 좌석은 에이전트(claude·agy) 둘이 모두 배석한다.
# gemini CLI 는 2026-10-06 소유자 결정으로 좌석에서 빠졌다 (지원 종료). 되살리려면 소유자 결정이 필요하다.
SEED = {
    "default": [
        {"cli": "agy",    "model": "gemini-3.8-flash-medium", "effort": "medium"},
        {"cli": "claude", "model": "opus",                    "effort": "medium"},
        {"cli": "claude", "model": "sonnet",                  "effort": "medium"},
    ],
    "fast": [
        {"cli": "agy",    "model": "gemini-3.8-flash-low",            "effort": "low"},
        {"cli": "claude", "model": "claude-haiku-4-5-20251001",       "effort": "low"},
    ],
    "max": [
        {"cli": "agy",    "model": "gemini-3.8-flash-medium", "effort": "medium"},
        {"cli": "claude", "model": "opus",                    "effort": "medium"},
        {"cli": "claude", "model": "sonnet",                  "effort": "medium"},
        {"cli": "agy",    "model": "gemini-3.7-flash-medium", "effort": "medium"},
        {"cli": "agy",    "model": "gemini-3.6-flash-medium", "effort": "medium"},
    ],
}

env = os.environ.get("ASK_FEEDBACK_SEATS", "")
candidates = [
    (env, "ASK_FEEDBACK_SEATS"),
    (os.path.join(repo, ".claude/skills/ask-feedback/seats.json"), "저장소 명부"),
    (os.path.join(repo, "skills/ask-feedback/seats.json"), "저장소 명부"),
    (os.path.expanduser("~/.claude/ask-feedback/seats.json"), "홈 명부"),
]
if env and not os.path.exists(env):
    sys.exit(f"✖ ASK_FEEDBACK_SEATS 가 가리키는 파일이 없다: {env}")

presets, source, doc = SEED, "내장 시드", {}
for path, label in candidates:
    if path and os.path.exists(path):
        try:
            doc = json.load(open(path))
        except ValueError as e:
            sys.exit(f"✖ 명부 JSON 파싱 실패 ({path}): {e}")
        presets = doc.get("presets") or {}
        DENY.extend(doc.get("deny") or [])
        source = f"{label} {path}"
        break
AGY_ALLOW = doc.get("agy_allow") or []

# '_' 로 시작하는 키는 명부 안의 주석이다 — 프리셋으로 고르지 못하게 하고 목록에도 내지 않는다.
usable = [k for k in presets if not k.startswith("_")]
if preset not in usable:
    sys.exit(f"✖ 명부({source})에 프리셋 '{preset}' 이 없다. 있는 것: {', '.join(usable) or '없음'}")

def denied(cli, model):
    for pat in DENY:
        if fnmatch.fnmatch(model, pat) or fnmatch.fnmatch(f"{cli}:{model}", pat):
            return pat
    return None

seats, dropped = [], []
for row in presets[preset]:
    cli = row.get("cli", ""); model = row.get("model", ""); effort = row.get("effort", "") or ""
    if cli not in ("claude", "agy"):
        hint = " — gemini CLI 는 2026-10-06 소유자 결정으로 좌석에서 빠졌다" if cli == "gemini" else ""
        sys.exit(f"✖ 쓸 수 없는 CLI: {cli!r} (claude|agy){hint}")
    if cli == "agy" and AGY_ALLOW and not any(fnmatch.fnmatch(model, a) for a in AGY_ALLOW):
        dropped.append(f"{cli} {model} (agy 허용 목록 밖: {', '.join(AGY_ALLOW)})")
        continue
    pat = denied(cli, model)
    if pat:
        dropped.append(f"{cli} {model} (deny: {pat})")
        continue
    # CLI 별 effort 규약 검사 — 어기면 CLI 가 좌석을 거부해 조용히 0건이 된다.
    if cli == "agy":
        suffix = model.rsplit("-", 1)[-1] if model.rsplit("-", 1)[-1] in ("low", "medium", "high") else ""
        if effort != suffix:
            sys.exit(f"✖ agy 좌석의 effort 는 모델 접미사와 같아야 한다(접미사 없으면 빈 칸): {model} effort={effort!r} ≠ {suffix!r}")
    seats.append([cli, model, effort])

# 쿼터 대체 — agy 좌석만. 판단 불가(조회 실패)면 그대로 둔다.
swaps, notes = [], []
if os.environ.get("ASK_FEEDBACK_NO_QUOTA") != "1" and any(s[0] == "agy" for s in seats):
    quota = os.path.join(os.environ["LIB"], "agy-quota.sh")
    # agy 조회는 한 번만 — 좌석마다 agy-quota.sh 가 /quota·models 를 다시 부르지 않게 파일로 넘긴다 (시험용 지정이 있으면 그대로 둔다).
    import atexit, shutil, tempfile
    tmp = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, tmp, True)
    wt = os.path.join(os.environ["LIB"], "with-timeout.sh")
    for key, cmd in (("ASK_FEEDBACK_AGY_QUOTA_JSON", ["agy", "-p", "/quota", "--output-format", "json"]), ("ASK_FEEDBACK_AGY_MODELS", ["agy", "models"])):
        if not os.environ.get(key):
            out = os.path.join(tmp, key)
            with open(out, "w") as f:
                subprocess.run(["sh", wt, "40"] + cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL)
            os.environ[key] = out
    roster_agy = [row.get("model", "") for k, v in presets.items() if not k.startswith("_") for row in v if row.get("cli") == "agy"]
    roster_agy += [row.get("model", "") for row in (doc.get("catalog") or {}).get("agy") or []]
    # 대체 후보는 허용 목록(있으면) 또는 명부에 적힌 agy 모델로 한정한다 — 처음 보는 모델로는 자동으로 바꾸지 않는다.
    swap_allow = AGY_ALLOW or [m for m in roster_agy if m]
    kept = []
    for i, (cli, model, effort) in enumerate(seats):
        if cli != "agy":
            kept.append([cli, model, effort]); continue
        taken = [s[1] for s in kept + seats[i + 1:] if s[0] == "agy"]
        cmd = ["sh", quota, "pick", model]
        for a in swap_allow: cmd += ["--allow", a]
        for d in DENY: cmd += ["--deny", d]
        for m in taken: cmd += ["--taken", m]
        r = subprocess.run(cmd, capture_output=True, text=True)
        msg = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""
        if r.returncode == 0 and r.stdout.strip():
            new = r.stdout.strip()
            if new != model:
                tail = new.rsplit("-", 1)[-1]
                effort = tail if tail in ("low", "medium", "high") else ""
                swaps.append(msg)
            kept.append([cli, new, effort])
        elif r.returncode == 3:
            dropped.append(f"{cli} {model} ({msg})")
        else:
            notes.append(msg or f"{model} 쿼터 판단 불가")
            kept.append([cli, model, effort])
    seats = kept
    known = list(DENY) + list(AGY_ALLOW) + [m for m in roster_agy if m]
    r = subprocess.run(["sh", quota, "unknown"] + known, capture_output=True, text=True)
    if r.returncode == 0:
        seen_path = os.environ.get("ASK_FEEDBACK_SEEN") or os.path.expanduser("~/.claude/ask-feedback/agy-models-seen.txt")
        first = not os.path.exists(seen_path)
        seen = set() if first else set(open(seen_path).read().split())
        # 본 목록에는 지금 agy 목록 전체를 적는다 — 저장소마다 명부가 달라도 「처음 봄」은 이 머신 기준으로 한 번만 뜬다.
        listed = [l.split("\t")[0].strip() for l in open(os.environ["ASK_FEEDBACK_AGY_MODELS"]) if "\t" in l]
        new_models = [m for m in r.stdout.split() if m not in seen]
        if new_models and not first:
            notes.append(f"새 agy 모델(처음 봄 — 좌석에 쓰려면 소유자 결정 후 명부에 넣는다): {', '.join(new_models)}")
        unseen = [m for m in listed if m not in seen]
        if unseen:
            os.makedirs(os.path.dirname(seen_path), exist_ok=True)
            with open(seen_path, "a") as f:
                f.write("".join(m + "\n" for m in unseen))

seats = [f"s{n}|{cli}|{model}|{effort}" for n, (cli, model, effort) in enumerate(seats, 1)]

if not seats:
    print(f"명부: {source} · 프리셋 {preset} · 제외 {len(dropped)}석 — 남은 좌석 없음", file=sys.stderr)
    sys.exit(2)

shell_seats = sum(1 for s in seats if s.split("|")[1] in ("claude", "agy"))
print(f"명부: {source} · 프리셋 {preset} · {len(seats)}석" +
      (f" · {'; '.join(swaps)}" if swaps else "") +
      (f" · 제외: {'; '.join(dropped)}" if dropped else ""), file=sys.stderr)
for note in notes:
    print(f"⚠ {note}", file=sys.stderr)
if shell_seats < 2:
    print(f"⚠ 셸 좌석이 {shell_seats}석뿐이다 (claude·agy 기준 최소 2석). 확인 명령을 돌릴 좌석이 부족하다.", file=sys.stderr)
missing = {"claude", "agy"} - {s.split("|")[1] for s in seats}
if missing:
    print(f"⚠ 배석하지 않은 에이전트: {', '.join(sorted(missing))}", file=sys.stderr)

print("\n".join(seats))
PY
