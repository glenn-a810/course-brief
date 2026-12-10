#!/bin/sh
# 공용 모델 해석 헬퍼 — ask-* 스킬 전용.
# 사용법: resolve-model.sh {claude|gemini|agy} [사용자 지정 모델명]
# 출력 규약:
#   - 빈 출력(exit 0) = 모델 미지정 → 호출부는 --model 플래그 자체를 생략하여 CLI 기본 모델 사용
#   - 그 외 = 해석된 모델명 한 줄. 별칭(한글 포함)만 매핑하고, 모르는 값은 검증 없이 그대로
#     패스스루한다 (CLI가 아는 최신 모델명을 스킬이 목록으로 재검증하지 않는다).
# 호출부 규약: 해석된 모델명으로 CLI 호출이 실패하면 --model 없이(기본 모델) 1회 재시도하고,
#   리포트에 폴백 사실을 명시한다.
set -eu

CLI=${1:?"사용법: resolve-model.sh {claude|gemini|agy} [모델명]"}
INPUT=${2:-}

# 미지정 → 빈 출력 (기본 모델)
[ -n "$INPUT" ] || exit 0

case "$CLI" in
  claude)
    # Claude Code CLI는 별칭(sonnet/opus/haiku/...)을 자체적으로 최신 버전에 매핑한다.
    # 별칭 판정은 단어 전체 일치(영문) 또는 한글 표기만 — "claude-sonnet-4-5" 같은
    # 정확한 모델 ID가 부분 일치로 별칭에 뭉개져 버전 고정이 유실되는 것을 막는다.
    case "$INPUT" in
      [Ss]onnet|*소넷*)          echo "sonnet" ;;
      [Oo]pus|*오푸스*)          echo "opus" ;;
      # 하이쿠만 별칭이 아니라 정확한 ID — 별칭 haiku 가 세션에 따라 claude-sonnet-5 로
      # 라우팅된 실측(3.6배 비용)이 있다. SKILL.md 좌석 구성 참조.
      [Hh]aiku|*하이쿠*|*하이크*) echo "claude-haiku-4-5-20251001" ;;
      [Ff]able|*페이블*)         echo "fable" ;;
      *) echo "$INPUT" ;;
    esac
    ;;
  gemini)
    # Gemini CLI도 별칭(pro/flash/...)을 자체 라우팅한다. 영문은 단어 전체 일치만 별칭 처리.
    case "$INPUT" in
      flash-lite|[Ll]ite|*라이트*) echo "flash-lite" ;;
      [Ff]lash|*플래시*)           echo "flash" ;;
      [Pp]ro|*프로*)               echo "pro" ;;
      [Aa]uto|*오토*)              echo "auto" ;;
      *) echo "$INPUT" ;;
    esac
    ;;
  agy)
    # Antigravity는 전체 모델명 문자열을 요구하므로 `agy models` 실측 목록에서 동적 해석한다.
    CACHE="${TMPDIR:-/tmp}/agy_models.cache"
    NOW=$(date +%s)
    MTIME=$( (stat -c %Y "$CACHE" 2>/dev/null || stat -f %m "$CACHE" 2>/dev/null) || echo 0 )
    if [ ! -s "$CACHE" ] || [ $((NOW - MTIME)) -gt 14400 ]; then
      # 임시 파일에 받아 성공했을 때만 갈아끼운다. `agy models > "$CACHE"` 로 직접 쓰면
      # 리다이렉션이 실행 **전에** 파일을 비워, agy 가 한 번만 실패해도(네트워크·PATH)
      # 멀쩡하던 목록이 0바이트로 날아가고 이후 별칭 지정이 전부 기본 모델로 샌다.
      # `agy models` 는 멈출 수 있다 (2026-08-31 실측: 30초 초과 무응답). 상한을 건다 —
      # 여기서 막히면 모델 해석 단계에서 스킬 전체가 정지한다.
      # 인자를 담은 변수를 언쿼팅 실행(`$_fetch`)하지 않는다 — sh 에서는 단어
      # 분리로 동작하지만 zsh 는 쪼개지 않아 호출자 환경이 바뀌면 깨진다.
      # 분기해서 명령을 직접 쓴다.
      _new="$CACHE.$$"
      _wt="$(dirname "$0")/with-timeout.sh"
      # `|| true` 를 빼지 않는다 — 이 파일은 `set -e` 다. 조회가 실패하거나
      # 타임아웃(124)이면 스크립트가 그 자리에서 죽어, 호출부는 빈 출력과 함께
      # rc=124 를 받는다. 폴백(기존 캐시 사용)이 통째로 건너뛰어진다.
      if [ -r "$_wt" ]; then
        sh "$_wt" 20 agy models > "$_new" 2>/dev/null || true
      else
        agy models > "$_new" 2>/dev/null || true
      fi
      if [ -s "$_new" ]; then
        mv "$_new" "$CACHE"
      else
        rm -f "$_new"   # 갱신 실패·시간 초과 — 기존(만료됐어도 유효한) 캐시를 그대로 쓴다
      fi
    fi
    # `agy models` 출력은 `모델ID<TAB>표시명` 2컬럼이다. 반드시 첫 컬럼만 뽑는다 —
    # 줄 전체를 넘기면 `agy --model "gemini-3.1-pro-high<TAB>Gemini 3.1 Pro (High)"` 가 되어
    # `invalid model selection` 으로 매번 실패한다 (2026-08-31 실측).
    # 계열 필터 내에서 최신 버전 + 상위 티어((High) > (Medium) > (Low)) 우선 선택
    # $1 = 계열 패턴, $2 = 요청 티어(선택). 티어를 주면 그 티어를 먼저 찾는다 —
    # 없이 부르면 무조건 (High) 가 잡혀 "medium 을 지정했는데 최상위 티어로 호출"된다.
    pick_best() {
      _c=$(grep -i "$1" "$CACHE" || true)
      [ -n "$_c" ] || return 0
      if [ -n "${2:-}" ]; then
        _hit=$(printf '%s\n' "$_c" | grep -F "($2)" | sort -V | tail -n 1)
        if [ -n "$_hit" ]; then printf '%s\n' "$_hit" | cut -f1; return 0; fi
      fi
      for tier in "(High)" "(Medium)" ""; do
        _hit=$(printf '%s\n' "$_c" | grep -F "$tier" | sort -V | tail -n 1)
        if [ -n "$_hit" ]; then printf '%s\n' "$_hit" | cut -f1; return 0; fi
      done
    }
    RESOLVED=""
    if [ -s "$CACHE" ]; then
      case "$INPUT" in
        [Pp]ro|*프로*)
          RESOLVED=$(pick_best "pro") ;;
        [Mm]edium|*미디움*)
          RESOLVED=$(pick_best "flash" "Medium") ;;
        [Ff]lash|*플래시*)
          RESOLVED=$(pick_best "flash") ;;
        *)
          # 실측 목록에 부분 일치하면 그 실측 모델ID(첫 컬럼)를, 아니면 입력 그대로 패스스루
          RESOLVED=$(grep -iF "$INPUT" "$CACHE" | head -n 1 | cut -f1 || true) ;;
      esac
    fi
    if [ -n "$RESOLVED" ]; then
      echo "$RESOLVED"
    elif printf '%s' "$INPUT" | grep -qiE '^(pro|flash|프로|플래시|미디움|medium)$'; then
      # 별칭인데 동적 조회가 불가하면 억지 추측 대신 기본 모델로 폴백 (빈 출력)
      echo "⚠ agy 모델 목록 조회 실패 — 기본 모델로 폴백합니다." >&2
      exit 0
    else
      echo "$INPUT"
    fi
    ;;
  *)
    echo "✖ 알 수 없는 CLI: $CLI (claude|gemini|agy 중 하나)" >&2
    exit 1
    ;;
esac
