#!/bin/sh
# 회차 성적 기록 — ask-feedback 전용. 리포트를 낸 직후 한 번 돌린다.
# 사용법: record-round.sh <안건 한 줄> <프리셋> < 좌석성적.tsv
# 표준입력: 좌석 한 줄씩, 탭 12칸 구분 —
#   CLI<TAB>실제모델ID<TAB>effort<TAB>상태<TAB>초<TAB>발견<TAB>수용<TAB>기각<TAB>보류<TAB>신규<TAB>반향<TAB>정합수용
#   정합수용: 수용 중 정합성 묶음(인용 경로·개수·내부 불일치·낡음) 수. 수용에 포함된 부분집합이다.
#   상태: 수확 | 타임아웃 | 실패 | 프리플라이트사망
#   사망·타임아웃 좌석도 반드시 넣는다 (0 으로 채운다) — 생존율이 좌석 편성의 절반이다.
# 기록 위치: $ASK_FEEDBACK_LEDGER, 없으면 ~/.claude/ask-feedback/ledger.jsonl
#   저장소가 아니라 홈에 쌓는다 — 모델의 효용은 저장소가 아니라 모델의 성질이고,
#   파생본(nx-work-v3·courtyard-marriot)의 회차까지 한 장부에 모여야 표본이 빨리 찬다.
#   대신 줄마다 repo 를 적어 저장소별로 갈라 볼 수 있게 한다.
set -eu

AGENDA=${1:?"사용법: record-round.sh <안건> <프리셋> < 좌석성적.tsv"}
PRESET=${2:?"사용법: record-round.sh <안건> <프리셋> < 좌석성적.tsv"}
LEDGER=${ASK_FEEDBACK_LEDGER:-$HOME/.claude/ask-feedback/ledger.jsonl}
REPO=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
mkdir -p "$(dirname "$LEDGER")"

# ⚠ 표준입력을 먼저 변수로 빨아들인다 — 아래 python 힙독이 스크립트의 stdin 을 가져가
#    파이프로 들어온 TSV 가 통째로 사라진다 (2026-09-15 실측: "표준입력이 비었다").
ROWS=$(cat)

AGENDA="$AGENDA" PRESET="$PRESET" LEDGER="$LEDGER" REPO="$REPO" ROWS="$ROWS" python3 - <<'PY'
import binascii, datetime, json, os, sys

cols = ["cli", "model", "effort", "status", "sec", "findings", "accept", "reject", "hold", "novel", "echo", "consistency"]
nums = {"sec", "findings", "accept", "reject", "hold", "novel", "echo", "consistency"}
ok = {"수확", "타임아웃", "실패", "프리플라이트사망"}
ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
# 회차 ID 는 초 단위 타임스탬프 + 난수 4자 — 같은 초에 두 회차를 기록해도 한 회차로 뭉개지지 않는다.
round_id = ts.replace(":", "").replace("-", "")[:15] + "-" + binascii.hexlify(os.urandom(2)).decode()

rows = []
for n, line in enumerate(os.environ["ROWS"].splitlines(), 1):
    if not line.strip():
        continue
    f = line.split("\t")
    if len(f) != len(cols):
        sys.exit(f"✖ {n}번째 줄의 칸이 {len(f)}개다 (탭 구분 {len(cols)}칸 필요): {line!r}")
    rec = dict(zip(cols, (x.strip() for x in f)))
    if rec["status"] not in ok:
        sys.exit(f"✖ {n}번째 줄의 상태가 {rec['status']!r} 다. 가능: {' | '.join(ok)}")
    for k in nums:
        try:
            rec[k] = int(rec[k] or 0)
        except ValueError:
            sys.exit(f"✖ {n}번째 줄의 {k} 가 숫자가 아니다: {rec[k]!r}")
    if rec["consistency"] > rec["accept"]:
        sys.exit(f"✖ {n}번째 줄의 정합수용({rec['consistency']})이 수용({rec['accept']})보다 많다 — 정합수용은 수용의 부분집합이다.")
    if rec["findings"] and rec["accept"] + rec["reject"] + rec["hold"] > rec["findings"]:
        print(f"⚠ {n}번째 줄: 판정 합({rec['accept']+rec['reject']+rec['hold']})이 발견({rec['findings']})보다 많다 — 묶음 판정이면 정상, 아니면 세는 기준을 확인하라.", file=sys.stderr)
    rec.update(round=round_id, ts=ts, repo=os.environ["REPO"],
               agenda=os.environ["AGENDA"], preset=os.environ["PRESET"])
    rows.append(rec)

if not rows:
    sys.exit("✖ 좌석 성적 TSV 가 비었다. 표준입력으로 파이프해 넣어라.")

with open(os.environ["LEDGER"], "a") as fh:
    for rec in rows:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"기록: {os.environ['LEDGER']} · 회차 {round_id} · {len(rows)}석", file=sys.stderr)
PY
