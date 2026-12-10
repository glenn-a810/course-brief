#!/bin/sh
# 좌석 성적 집계 — ask-feedback 전용. 리포트 「좌석 성적 누계」 절에 출력을 그대로 붙인다.
# 사용법: seat-score.sh [최근 회차 수]   (기본 10. 0 이면 전체)
# 읽는 곳: $ASK_FEEDBACK_LEDGER, 없으면 ~/.claude/ask-feedback/ledger.jsonl
#
# 점수 = 회차당 유용 발견 = (실질수용*2 + 보류*1) / 참가 회차.  실질수용 = 수용 - 정합수용.
#   정합성 수용(인용 경로·개수·내부 불일치·낡음)은 0점 — 반영은 하지만 좌석의 효용으로 치지 않는다 (소유자 2026-10-15).
#   정합수용 칸이 없는 옛 기록은 0 으로 본다(전부 실질로 셈).
#   기각은 0점이되 감점하지 않는다
#   — 기각된 의견도 반증 과정에서 사실을 하나 확정시키므로 해가 아니라 무익일 뿐이다.
# 판정은 제안이지 자동 적용이 아니다. 실제 배제는 사용자가 seats.json 의 deny 에 넣어야 한다.
set -eu

LEDGER=${ASK_FEEDBACK_LEDGER:-$HOME/.claude/ask-feedback/ledger.jsonl}
WINDOW=${1:-10}
[ -f "$LEDGER" ] || { echo "장부가 아직 없다: $LEDGER (record-round.sh 로 회차를 기록하면 생긴다)" >&2 ; exit 1 ; }

LEDGER="$LEDGER" WINDOW="$WINDOW" python3 - <<'PY'
import json, os
from collections import OrderedDict

window = int(os.environ["WINDOW"])
recs = []
for line in open(os.environ["LEDGER"], errors="replace"):
    line = line.strip()
    if line:
        try:
            recs.append(json.loads(line))
        except ValueError:
            continue

rounds = sorted({r.get("round", "") for r in recs})
kept = set(rounds[-window:]) if window else set(rounds)
recs = [r for r in recs if r.get("round") in kept]
if not recs:
    raise SystemExit("집계할 회차가 없다.")

agg = OrderedDict()
for r in recs:
    key = (r.get("cli", "?"), r.get("model", "?"))
    a = agg.setdefault(key, dict(n=0, alive=0, sec=0, find=0, acc=0, con=0, rej=0, hold=0, nov=0, ech=0, rounds=[]))
    a["n"] += 1
    a["rounds"].append((r.get("round", ""), r.get("status", "")=="수확", (r.get("accept", 0) or 0) - (r.get("consistency", 0) or 0)))
    if r.get("status") == "수확":
        a["alive"] += 1
    for k, f in (("sec", "sec"), ("find", "findings"), ("acc", "accept"),
                 ("con", "consistency"), ("rej", "reject"), ("hold", "hold"), ("nov", "novel"), ("ech", "echo")):
        a[k] += r.get(f, 0) or 0

print(f"좌석 성적 누계 — 최근 {len(kept)}회차 ({rounds[-1] if rounds else '-'} 까지) · 장부 {os.environ['LEDGER']}")
print()
print("| CLI | 모델 | 회차 | 생존 | 발견 | 수용 | 정합 | 기각 | 보류 | 신규율 | 점수 | 판정 |")
print("| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | :-- |")

verdicts = []
def score_of(a):
    return ((a["acc"] - a["con"]) * 2 + a["hold"]) / max(a["n"], 1)

for (cli, model), a in sorted(agg.items(), key=lambda kv: -score_of(kv[1])):
    score = score_of(a)
    alive = a["alive"] / a["n"]
    novel = a["nov"] / a["find"] if a["find"] else 0.0
    recent = sorted(a["rounds"])[-5:]
    if a["n"] >= 3 and alive < 0.5:
        v = "🔴 좌석 점검 — 생존율 미달"
    elif len(recent) >= 3 and sum(x[2] for x in recent) == 0:
        v = "🔴 탈락 후보 — 최근 실질 수용 0건"
    elif a["n"] < 3:
        v = "⚪ 표본 부족"
    elif score >= 1.0:
        v = "🟢 유지"
    else:
        v = "🟡 관찰"
    verdicts.append((cli, model, v, score, a))
    print(f"| {cli} | {model} | {a['n']} | {alive:.0%} | {a['find']} | {a['acc']} | {a['con']} | {a['rej']} | {a['hold']} | {novel:.0%} | {score:.2f} | {v} |")

print()
print("점수 = ((수용−정합)×2 + 보류×1) / 참가 회차 · 정합 = 수용 중 정합성 지적(0점) · 신규율 = 신규 발견 / 전체 발견 · 판정 기준: 🔴 3회차 이상 참가에 생존율 50% 미만 또는 최근 3~5회차 실질 수용 0건 · ⚪ 3회차 미만 · 🟢 점수 1.00 이상 · 🟡 그 외")

drop = [(c, m) for c, m, v, _, _ in verdicts if v.startswith("🔴")]
if drop:
    print()
    print("### 탈락 후보 — 사용자 결정 필요")
    for c, m in drop:
        print(f"- `{c} {m}` — seats.json 의 `deny` 에 `\"{m}\"` 을 넣으면 다음 회차부터 빠진다. 뺄지 한 단계 더 볼지 정해달라.")
PY
