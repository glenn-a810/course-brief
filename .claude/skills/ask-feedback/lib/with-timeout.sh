#!/bin/sh
# 공용 타임아웃 래퍼 — ask-* 스킬 전용.
# 사용법: with-timeout.sh <초> <명령> [인자...]
# 종료코드: 명령의 종료코드 그대로. 시간 초과로 강제 종료했으면 124 (GNU timeout 규약).
#
# 왜 외부 바이너리를 쓰지 않는가 (2026-08-31 실측):
#   1. 이 머신에는 `timeout` 도 `gtimeout` 도 없다. 기존 스킬들은
#        command -v timeout >/dev/null && TIMEOUT_CMD="timeout 75"
#      패턴을 썼는데, 없으면 TIMEOUT_CMD 가 빈 문자열이 되어 **타임아웃이 조용히 사라진다**.
#      ask-council 은 "타임아웃 75초"를 출력하면서 실제로는 무한 대기했다.
#   2. 설치돼 있어도 깨진다 — zsh 는 "timeout 75" 처럼 인자를 담은 변수를 단어 분리하지
#      않아 `command not found: timeout 75` 가 된다. 기본 셸이 /bin/zsh 다.
#   그래서 의존성 없이 쉘 워치독으로 직접 구현한다.
set -u

SECS=${1:?"사용법: with-timeout.sh <초> <명령> [인자...]"}
shift
[ $# -gt 0 ] || { echo "✖ with-timeout.sh: 실행할 명령이 없습니다" >&2; exit 2; }

# 타임아웃 여부를 종료코드가 아니라 마커 파일로 판정한다.
# 종료코드만으로는 "SIGTERM 으로 죽음"과 "시간 초과로 죽임" 을 구분할 수 없다.
MARK=$(mktemp)
cleanup() { rm -f "$MARK"; }
trap cleanup EXIT INT TERM

# 자손까지 훑어 내려가며 종료한다. 직속 자식 PID 하나만 때리면 claude/gemini 가 띄운
# 손자 프로세스가 살아남아, 124 를 반환한 뒤에도 실제 작업이 계속 돈다 (2026-08-31 실측).
# 부모를 **먼저** 때린다. 자식(`sleep`)부터 죽이면 부모 쉘이 sleep 이 끝난 줄 알고
# 다음 줄로 진행해 버린다 — 정상 종료를 타임아웃으로 오판하던 원인이었다.
kill_tree() {
  _p=$1 ; _sig=$2
  # 자손 목록을 **먼저 수집**한다 — 부모를 죽이고 나면 자식이 init 으로 재부모화돼
  # `pgrep -P` 로 더 이상 찾을 수 없다.
  _kids=$(pgrep -P "$_p" 2>/dev/null)
  kill "-$_sig" "$_p" 2>/dev/null
  for _c in $_kids; do kill_tree "$_c" "$_sig"; done
}

# POSIX sh 는 잡 제어가 꺼진 상태에서 비동기 명령의 stdin 을 /dev/null 로 붙인다.
# 그대로 두면 `printf ... | with-timeout.sh 5 cat` 의 입력이 통째로 사라진다.
exec 3<&0
"$@" <&3 &
cmd_pid=$!

# ⚠ 워치독의 stdout/stderr 를 반드시 끊는다.
#   안 끊으면 워치독 안의 `sleep` 이 호출부의 파이프를 계속 붙잡아,
#   명령이 즉시 끝나도 `out=$(with-timeout.sh 120 ...)` 가 EOF 를 못 받고
#   타임아웃 시간만큼 통째로 블록된다 (실측: 10초 지정 시 `echo hi` 에 10초).
#   마커는 kill 보다 **먼저** 쓴다 — 순서가 반대면 wait 이 먼저 깨어나 오판한다.
(
  sleep "$SECS"
  # sleep 이 중간에 끊겨도 여기로 흘러온다. 명령이 이미 끝났으면 마커를 쓰지 않는다 —
  # 이 확인이 없으면 빨리 끝난 명령이 124 로 보고된다.
  kill -0 "$cmd_pid" 2>/dev/null || exit 0
  echo timeout > "$MARK"
  kill_tree "$cmd_pid" TERM
  sleep 2
  kill_tree "$cmd_pid" KILL
) >/dev/null 2>&1 &
watch_pid=$!

wait "$cmd_pid" 2>/dev/null
rc=$?

if [ -s "$MARK" ]; then
  # 타임아웃 경로 — 워치독이 자손 정리(TERM → 2초 → KILL)를 끝내도록 **기다린다**.
  # 여기서 워치독을 죽여버리면 재귀 도중에 끊겨 손자 프로세스가 살아남는다.
  wait "$watch_pid" 2>/dev/null
  rc=124
else
  # 정상 종료 경로 — 워치독만 죽이면 그 안의 `sleep` 이 고아로 남는다. 트리째 정리한다.
  kill_tree "$watch_pid" TERM
  wait "$watch_pid" 2>/dev/null
fi

exit $rc
