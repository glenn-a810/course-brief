#!/usr/bin/env bash
# humanize-reminder.sh 의 판정 테스트. 실행: .claude/hooks/test-humanize-reminder.sh
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
HOOK="$HERE/humanize-reminder.sh"
PROJ="/tmp/humanize-test-proj"
export CLAUDE_PROJECT_DIR="$PROJ"
export TMPDIR="$(mktemp -d)"

pass=0; fail=0

run() { # run <session_id> <file_path>
  jq -n --arg s "$1" --arg f "$2" --arg c "$PROJ" \
    '{session_id:$s, cwd:$c, hook_event_name:"PostToolUse", tool_name:"Write", tool_input:{file_path:$f}}' \
    | "$HOOK"
}

expect() { # expect <name> <want: hit|none> <output>
  local name="$1" want="$2" out="$3" got=none
  if [ -n "$out" ]; then
    if echo "$out" | jq -e '.hookSpecificOutput.hookEventName == "PostToolUse" and (.hookSpecificOutput.additionalContext | contains("humanizer"))' >/dev/null 2>&1; then
      got=hit
    else
      got=bad
    fi
  fi
  if [ "$got" = "$want" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $name: want=$want got=$got out=$out"; fi
}

out=$(run s1 "$PROJ/README.md"); expect "01 README" hit "$out"
echo "$out" | jq -e --arg f "$PROJ/README.md" '.hookSpecificOutput.additionalContext | contains($f)' >/dev/null 2>&1 \
  && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL 01b path not in context"; }
expect "02 spec"            none "$(run s2 "$PROJ/specs/001-x/spec.md")"
expect "03 superpowers"     none "$(run s3 "$PROJ/docs/superpowers/plans/a.md")"
expect "04 repeat"          none "$(run s1 "$PROJ/README.md")"
expect "05 py"              none "$(run s5 "$PROJ/src/a.py")"
out=$(run s6 "/private/tmp/claude-1/scratchpad/x/page.html"); expect "06 scratch html" hit "$out"
echo "$out" | jq -e '.hookSpecificOutput.additionalContext | contains("태그·요소·아이콘은 지우지 않는다")' >/dev/null 2>&1 \
  && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL 06b html rule missing"; }
echo "$(run s6md "$PROJ/docs/a.md")" | jq -e '.hookSpecificOutput.additionalContext | contains("태그·요소") | not' >/dev/null 2>&1 \
  && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL 06c html rule leaked into md"; }
expect "07 CLAUDE.md"       none "$(run s7 "$PROJ/CLAUDE.md")"
expect "08 memory"          none "$(run s8 "$HOME/.claude/projects/p/memory/m.md")"
expect "09 korean space"    hit  "$(run s9 "$PROJ/docs/notion/보고서/a b.md")"
out=$(echo '{' | "$HOOK"); rc=$?
[ "$rc" -eq 0 ] && pass=$((pass+1)) || { fail=$((fail+1)); echo "FAIL 10 rc=$rc"; }
expect "10 broken json"     none "$out"
expect "11 eval workspace"  none "$(run s11 "$PROJ/x-workspace/iteration-1/out.md")"
expect "12 derivatives"     none "$(run s12 "$PROJ/docs/derivatives.md")"
# 리뷰 지적: 저장소 밖 경로에 저장소용 제외 규칙이 걸리면 안 된다
expect "13 scratch of *workspace project" hit "$(run s13 "/private/tmp/claude-1/-tmp-example-workspace/abc/scratchpad/x/page.html")"
expect "14 outside specs dir" hit  "$(run s14 "$HOME/notes/specs/report.md")"
expect "15 outside eval ws"  none "$(run s15 "/private/tmp/claude-1/x/scratchpad/eli5-workspace/iteration-1/a/page.html")"
# 리뷰 지적: 기록을 못 남기면 안내도 하지 않는다 (루프 방지)
out=$(TMPDIR=/nonexistent/x run s16 "$PROJ/guide.md" 2>&1); expect "16 unwritable tmp" none "$out"
# 파생 저장소 배치: 에이전트가 읽는 스킬·메모리·템플릿·작업 기록은 제외한다
expect "17 root skills"     none "$(run s17 "$PROJ/skills/foo/SKILL.md")"
expect "18 agents skills"   none "$(run s18 "$PROJ/.agents/skills/x/SKILL.md")"
expect "19 ai memory"       none "$(run s19 "$PROJ/.ai/memory/topics/a.md")"
expect "20 root memory"     none "$(run s20 "$PROJ/memory/facts/a.md")"
expect "21 specify"         none "$(run s21 "$PROJ/.specify/templates/spec-template.md")"
expect "22 superpowers sdd" none "$(run s22 "$PROJ/.superpowers/sdd/x/progress.md")"
expect "23 SOUL.md"         none "$(run s23 "$PROJ/SOUL.md")"
expect "24 USER.md"         none "$(run s24 "$PROJ/USER.md")"
expect "25 docs report"     hit  "$(run s25 "$PROJ/docs/reports/weekly.md")"

total=$((pass+fail))
if [ "$fail" -eq 0 ]; then echo "PASS $pass/$total"; else echo "FAIL $fail/$total"; exit 1; fi
