#!/bin/sh
# agy 쿼터 기반 좌석 모델 고르기 — ask-feedback·ask-agy 공용.
# 사용법:
#   agy-quota.sh pick MODEL [--allow GLOB]... [--deny GLOB]... [--taken MODEL]...
#     표준출력: 쓸 모델 한 줄 (그대로 쓰면 MODEL, 바꾸면 대체 모델)
#     표준오류: 바꿨으면 「대체: 원래 → 대체 (사유)」, 못 바꿨으면 「대체 없음 (사유)」
#     종료코드: 0 쓸 모델 있음 / 3 바꿔야 하는데 대체 없음 / 4 쿼터·모델 목록 조회 실패(판단 불가 — 호출자는 MODEL 을 그대로 쓴다)
#   agy-quota.sh unknown [KNOWN_GLOB]...
#     표준출력: `agy models` 중 어느 KNOWN_GLOB 에도 맞지 않는 모델 ID (명부에 없는 새 모델 — 좌석에 쓰려면 소유자 결정)
#
# 판단 근거는 `agy -p "/quota" --output-format json` (모델 호출 없음, 토큰 0) 과 `agy models` 다.
# 풀 소속은 /quota 그룹에서 읽는다 — 그룹 이름이 모델 표시명 계열과 같거나(예: "Gemini 4 Argon"),
# 그룹 설명 "Models within this group: A, B" 의 항목 단어가 모두 표시명에 들어 있으면(예: "Gemini Flash" ⊂ "Gemini 3.8 Flash") 그 풀이다.
# 풀의 버킷(주간·5시간) 중 가장 낮은 잔량이 ASK_FEEDBACK_QUOTA_MIN(기본 0.05) 미만이면 바닥난 것으로 본다.
#
# 대체 후보 규칙: 같은 공급자 접두사(모델 ID 첫 토큰, 예: gemini) · effort 접미사는 같은 것 → 낮은 것 순 (좌석 effort 는 medium 이하 규약)
#   · --allow 가 있으면 그중 하나에 맞아야 함 · --deny 에 안 맞아야 함 · --taken 에 없어야 함 · 풀 잔량이 기준 이상.
#   후보 순서는 `agy models` 출력 순서를 따른다.
# 시험용: ASK_FEEDBACK_AGY_QUOTA_JSON · ASK_FEEDBACK_AGY_MODELS 에 파일 경로를 주면 agy 대신 그 파일을 읽는다.
set -eu

DIR=$(cd "$(dirname "$0")" && pwd)
MODE=${1:-}
[ -n "$MODE" ] && shift

read_quota() {
  if [ -n "${ASK_FEEDBACK_AGY_QUOTA_JSON:-}" ]; then cat "$ASK_FEEDBACK_AGY_QUOTA_JSON"
  else sh "$DIR/with-timeout.sh" 40 agy -p "/quota" --output-format json < /dev/null 2>/dev/null || true; fi
}
read_models() {
  if [ -n "${ASK_FEEDBACK_AGY_MODELS:-}" ]; then cat "$ASK_FEEDBACK_AGY_MODELS"
  else sh "$DIR/with-timeout.sh" 40 agy models < /dev/null 2>/dev/null || true; fi
}

QUOTA=$(read_quota) MODELS=$(read_models) MODE="$MODE" python3 - "$@" <<'PY'
import fnmatch, json, os, re, sys

mode, args = os.environ["MODE"], sys.argv[1:]
floor = float(os.environ.get("ASK_FEEDBACK_QUOTA_MIN", "0.05"))
EFFORTS = ["low", "medium", "high"]

models = []  # (id, family) — family 는 표시명에서 "(Medium)" 같은 괄호를 뗀 것
for line in os.environ["MODELS"].splitlines():
    parts = line.split("\t")
    if len(parts) >= 2 and parts[0].strip():
        models.append((parts[0].strip(), re.sub(r"\s*\(.*\)\s*$", "", parts[1]).strip()))

if mode == "unknown":
    if not models:
        sys.exit(4)
    for mid, _ in models:
        if not any(fnmatch.fnmatch(mid, g) for g in args):
            print(mid)
    sys.exit(0)

if mode != "pick" or not args:
    sys.exit("사용법: agy-quota.sh pick MODEL [--allow GLOB]... [--deny GLOB]... [--taken MODEL]... | unknown [KNOWN_GLOB]...")

model, allow, deny, taken = args[0], [], [], set()
i = 1
while i < len(args):
    key = args[i]; val = args[i + 1] if i + 1 < len(args) else ""
    {"--allow": allow.append, "--deny": deny.append, "--taken": taken.add}.get(key, lambda v: sys.exit(f"알 수 없는 인자: {key}"))(val)
    i += 2

try:
    groups = json.loads(os.environ["QUOTA"])["command"]["data"]["groups"]
except (ValueError, KeyError, TypeError):
    groups = None
if not groups or not models:
    print(f"쿼터 판단 불가 (agy /quota·models 조회 실패) — {model} 그대로", file=sys.stderr)
    print(model)
    sys.exit(4)

def pool(family):
    words = set(family.lower().split())
    for g in groups:
        if g.get("name", "").strip().lower() == family.lower():
            return g
    for g in groups:
        desc = g.get("description", "")
        if "Models within this group:" not in desc:
            continue
        for item in desc.split(":", 1)[1].split(","):
            if item.strip() and set(item.strip().lower().split()) <= words:
                return g
    return None

def left(g):
    return min((b.get("remaining_fraction", 1) for b in g.get("buckets", [])), default=1)

family = dict(models)
def effort(mid):
    tail = mid.rsplit("-", 1)[-1]
    return tail if tail in EFFORTS else ""

reason = None
if model not in family:
    reason = "agy models 목록에 없음"
else:
    g = pool(family[model])
    if g is not None and left(g) < floor:
        reason = f"{g.get('name')} 잔량 {left(g) * 100:.1f}%"
if reason is None:
    print(model)
    sys.exit(0)

vendor, eff = model.split("-", 1)[0], effort(model)
order = [eff] + [e for e in reversed(EFFORTS[:EFFORTS.index(eff)])] if eff else [""]
for want in order:
    for mid, fam in models:
        if mid == model or mid in taken or effort(mid) != want or mid.split("-", 1)[0] != vendor:
            continue
        if allow and not any(fnmatch.fnmatch(mid, a) for a in allow):
            continue
        if any(fnmatch.fnmatch(mid, d) or fnmatch.fnmatch(f"agy:{mid}", d) for d in deny):
            continue
        g = pool(fam)
        if g is None or left(g) < floor:
            continue
        print(f"대체: {model} → {mid} ({reason})", file=sys.stderr)
        print(mid)
        sys.exit(0)
print(f"대체 없음: {model} ({reason}) — 같은 공급자·허용 범위 안에 잔량 있는 모델이 없다", file=sys.stderr)
sys.exit(3)
PY
