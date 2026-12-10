---
name: ask-feedback
description: Use when the user wants feedback from several sub-agents (claude, antigravity/agy) on a document, code, design or question in this workspace, with each opinion verified and judged accept/reject. Triggers include "피드백 받아봐", "서브에이전트들한테 피드백 요청해", "야. 너희끼리 회의해서 내용 정리좀 해봐", "너희끼리 회의해서 정리해줘", "너희끼리 논의해봐", "클로드랑 안티그랩한테 동시에 의견 구해줘", "/ask-feedback".
---

# 다중 에이전트 피드백 평가

<!-- 정본(bluehall). 배선 3곳: .claude/skills/ask-feedback/(lib 동봉) · .gemini/commands/ask-feedback.toml(본문 미러 — 수정 시 함께 갱신) · README.md 스킬 목록.
     파생본 3곳 — 개정하면 모두 내보낸다: nx-work-v3 skills/ask-feedback(경로 적응판) · courtyard-marriot(.claude/skills, 헤더만 적응) · daon .claude/skills + .agents/skills 두 사본.
     🚫 배포 제외(소유자 결정 2026-10-06, 계속 유지): work-v2 · poly-base · work-nx-v2. 사본이 있어도 내보내지 않는다 — 이 세 곳은 명부 외부화 이전 세대에 멈춰 있고 그대로 둔다.
     2026-09-11 ask-council 에서 개명 — 이 회차만 예외로 nx-work-v3 @9e9b6d1 에서 개정해 역이식했다.
     lib/: with-timeout.sh · select-seats.sh · agy-quota.sh · record-round.sh · seat-score.sh (필수) · resolve-model.sh (선택). seats.example.json 은 명부 양식.
     실측 근거는 nx-work-v3 memory/facts/ 에 있다 (본문 끝 「근거」). 이 파일에는 지침만 적는다. -->

**역할이 나뉜다.** 좌석(서브 에이전트)은 피드백을 낸다. 나(요청자)는 **평가자**다 — 내 의견을 보태지 않고, 좌석의 의견을 사실로 검증해 수용/기각을 판정하고 처리한다. 좌석끼리 대화·설득·합의는 없다. 보고에 "회의"·"합의" 라는 말을 쓰지 않는다.

## 루틴 — 네 단계

### 1단계. 요청을 상세화해 백그라운드로 발송

사용자 지시를 아래 틀로 상세화해 `AGENDA` 에 채운다. 전 좌석에 같은 프롬프트를 보내고, 좌석마다 개별 백그라운드로 띄운다 (「진행 보고」).

| 칸 | 채우는 것 |
| :--- | :--- |
| 목적 | 사용자가 이 피드백으로 무엇을 결정·개선하려는가. 사용자 표현 그대로 |
| 대상 | 저장소 안 경로(파일·디렉터리·커밋 범위). **내용을 붙여넣지 않고 경로만** — 좌석이 직접 읽는다 |
| 범위 | 볼 것 / 보지 않을 것 |
| 관점 | 사용자가 준 평가 기준. 없으면 "사실 오류·실제 동작과의 불일치·누락" |
| 제약 | 사용자가 이미 정한 것 — 재론 대상이 아님을 명시 |

상세화는 **"무엇을 어떤 기준으로 봐달라"까지**다. 내 진단·예상 답·"X 가 문제 같다"는 넣지 않는다 — 넣으면 좌석이 그것을 되돌려주고 독립 의견이 사라진다 (실측: 요약본 배포 시 레포 고유 발견 0건). 사용자 지시에 담긴 판단("~라더라")은 사실이 아니라 관점 칸으로 옮긴다.

발송하면서 상세화한 5칸을 사용자에게 한 번 보여준다. 승인은 기다리지 않는다.

**사용자에게 보여줄 때는 쉬운 말로 다시 쓴다**. 좌석에 보내는 `AGENDA` 는 경로·용어를 정확히 유지하고, 보여주는 쪽만 바꾼다.
- 칸 이름을 쉬운 말로: 왜 묻나 / 무엇을 보나 / 어디까지 보나 / 어떤 기준으로 보나 / 이미 정한 것.
- 칸마다 한두 문장. 일상어로 대상 자체를 설명한다. 비유·"~같은 것" 식 빗대기를 쓰지 않는다.
- 전문 용어를 피할 수 없으면 짧은 한 문장으로 뜻을 풀고 넘어간다. 경로는 그대로 적는다.

```
이번에 물어볼 내용
- 왜 묻나: 새 스킬 문서를 적힌 대로 따라 했을 때 실제로 되는지 알고 싶다.
- 무엇을 보나: .claude/skills/ask-feedback/SKILL.md 파일 하나.
- 어디까지 보나: 순서대로 하다가 막히는 곳. 어느 모델을 쓸지는 보지 않는다.
- 어떤 기준으로 보나: 틀린 내용, 해보면 다르게 되는 부분, 빠진 단계.
- 이미 정한 것: gemini-3.1-pro 는 쓰지 않는다. 이건 다시 따지지 않는다.
```

### 2단계. 수집 → 분류 → 판정

1. **수확.** 좌석별 원문과 **실제로 돈 모델 ID**를 뽑는다 (표준 호출 패턴 7번). 모델은 별칭(`opus`·`sonnet`)이 아니라 `claude-opus-5`·`claude-sonnet-5`·`gemini-3.8-flash-medium` 처럼 이름과 버전이 드러나는 ID 로 적는다.
2. **분류.** 좌석 원문을 발견 단위로 쪼갠 뒤 **같은 대상에 같은 주장**끼리 묶는다. 묶음마다 제기한 좌석을 실제 모델 ID 로 전부 적는다 (`claude-opus-5 · gemini-3.8-flash-medium` — 좌석 번호 `s2` 는 붙이지 않는다). 같은 대상이라도 결론이 반대면 묶지 않고 별도 묶음으로 두어 서로 짝을 표시한다.
   묶음마다 성격을 하나 붙인다 — **실질**: 이대로 진행하면 막히거나 재작업·설계 변경이 생긴다 / **정합성**: 인용 경로·줄·개수가 틀림, 문서 안 서로 어긋남, 작성 이후 낡음처럼 표기 수준이다. 성격은 보고에 무엇을 싣는지만 가른다 — 판정·처리·장부 기록은 같다.
3. **판정.** 묶음마다 **확인한 사실로만** 판정한다.
   - 로컬 사실(파일·동작): 좌석이 댄 명령을 다시 돌리거나 파일:줄을 직접 읽는다.
   - 외부 스펙(라이브러리·CLI·API·클라우드 서비스): Context7(`resolve-library-id` → `query-docs`)로 확인한다. Context7 에 없으면 공식 웹 매뉴얼을 읽는다. CLI 옵션 주장은 `--help` 를 먼저 본다.
   - 좌석 수·모델 명성·단정적 말투는 근거가 아니다. 여러 좌석이 같은 말을 해도 확인 전에는 판정하지 않는다.

| 판정 | 조건 | 사유 칸에 적는 것 |
| :--- | :--- | :--- |
| **수용** | 주장이 사실로 확인됐고, 대상·범위 안이며, 조치할 가치가 있다 | 확인 명령과 출력, 또는 문서 출처(Context7 라이브러리 ID·URL) |
| **기각** | 반증됐다. 또는 사실이지만 범위 밖·이미 처리됨·제약 칸과 충돌 | 반증 명령과 출력, 또는 걸린 범위·제약 |
| **판정 보류** | 확인 수단이 없다. 또는 사실은 맞지만 옵션 간 트레이드오프라 사용자 결정 사안이다 | 무엇을 시도했고 왜 확정 못했는지 / 옵션과 트레이드오프 |

사유가 "그럴 것이다·일반적으로" 로만 써지면 판정이 아니라 추정이다. 확인으로 돌아가거나 판정 보류로 둔다. "X 가 없다/지원 안 된다" 류 주장은 `--help`·grep·문서 한 번으로 갈리므로 판정 보류에 남기지 않는다.

### 3단계. 처리

묶음마다 셋 중 하나로 간다.

- **당연한 수용 → 반영하고 공유한다.** "당연"은 셋이 모두 맞을 때다: ① 사실로 확인됨 ② 수정이 대상 칸 안에서 국소적이고 되돌릴 수 있음 ③ 설계·범위·아키텍처·사용자 선호를 바꾸는 선택이 아님. 반영 후 검증 명령을 돌려 출력을 보고에 붙인다.
- **당연한 기각 → 반영 없이 공유한다.** 반증 근거 한 줄.
- **판정 보류, 또는 수용이지만 ③ 에 걸림 → 사용자에게 보고하고 결정을 받는다.** 반영하지 않는다.

반영의 한계:
- 이 스킬의 반영은 **로컬 작업 트리 수정**까지다. 외부 쓰기(GitLab·Notion·Jira), commit·push, 삭제·인프라 변경은 사용자 승인을 받는다.
- 안건이 질문·진단("왜/뭐지/원인이?")이면 반영하지 않고 판정까지만 보고한다.

### 4단계. 회차 성적 기록

보고를 낸 **직후** 좌석 성적을 장부에 남긴다. 좌석 편성을 고칠 근거는 이 장부뿐이다 — 기록을 건너뛰면 다음 회차에도 똑같이 쓸모없는 좌석을 쓴다.

```bash
# ⚠ `printf '%s\n'` 이 아니라 `%b` 다 — %s 는 인자의 \t 를 탭이 아니라 글자 두 개로 내보내
#    record-round.sh 가 "칸이 1개다" 로 거부한다 (2026-09-15 실측).
printf '%b\n' \
"agy\tgemini-3.8-flash-medium\tmedium\t수확\t210\t4\t2\t2\t0\t3\t1\t1" \
"claude\tclaude-opus-5\tmedium\t수확\t236\t5\t3\t1\t1\t4\t1\t0" \
"claude\tclaude-sonnet-5\tmedium\t타임아웃\t480\t0\t0\t0\t0\t0\t0\t0" \
| sh .claude/skills/ask-feedback/lib/record-round.sh "<안건 한 줄>" default

sh .claude/skills/ask-feedback/lib/seat-score.sh    # 누계 표 — 출력을 보고에 그대로 붙인다
```

- 칸 12개: `CLI · 실제모델ID · effort · 상태 · 초 · 발견 · 수용 · 기각 · 보류 · 신규 · 반향 · 정합수용`. 상태는 `수확`·`타임아웃`·`실패`·`프리플라이트사망` 넷 중 하나.
- **정합수용** = 수용 중 정합성 묶음(2단계 분류) 수. 수용의 부분집합이다. `seat-score.sh` 는 정합성 수용을 0점으로 친다 — 반영은 하되 좌석의 효용으로 세지 않는다 (소유자 2026-10-15).
- **모델은 별칭이 아니라 7번 수확이 찍은 실제 모델 ID 로 적는다.** 별칭으로 적으면 같은 모델이 장부에서 둘로 갈려 표본이 안 찬다.
- **사망·타임아웃 좌석도 0 으로 채워 넣는다.** 생존율이 좌석 편성의 절반이다. 빼면 죽은 좌석이 장부에서 무결점으로 보인다.
- 장부는 `~/.claude/ask-feedback/ledger.jsonl` (`$ASK_FEEDBACK_LEDGER` 로 바꿀 수 있다). 저장소가 아니라 홈에 쌓는다 — 모델의 효용은 저장소가 아니라 모델의 성질이고, 파생본의 회차까지 한 장부에 모여야 표본이 빨리 찬다. 줄마다 `repo` 가 있어 갈라 볼 수 있다.
- `seat-score.sh` 의 판정은 **제안이지 자동 적용이 아니다.** 🔴 가 나오면 보고의 「사용자 결정 필요」 절에 탈락 후보로 올리고, 사용자가 승인하면 `seats.json` 의 `deny` 에 넣는다. 승인 없이 좌석을 빼지 않는다.

## 원칙 3가지

1. **진단을 배포하지 않는다.** 1단계 참조.
2. **좌석의 근거는 재검증의 입력이다.** 좌석에게 발견마다 `[무엇이 문제인가 / 어떻게 확인했는가(명령 또는 파일:줄) / 그래서 무슨 일이 벌어지는가]` 셋을 요구하고, 셋을 못 채운 발견은 분류에 올리지 않는다. 셋을 채웠다는 것은 형식일 뿐이다 — 지어낸 명령과 오독한 파일:줄도 셋을 채운다.
3. **표를 세지 않는다.** 분류 표의 좌석 목록은 누가 말했는지의 기록이지 가중치가 아니다. 같은 프롬프트를 받은 모델들의 표는 독립이 아니다.

## 좌석 구성

좌석은 `id|CLI|모델|effort` 4열이다. **effort 는 medium 이하, thinking 은 CLI 가 허용하는 최저**로 둔다 (속도·비용 우선. 근거 무게가 떨어지면 「effort 되돌림 판정」으로 되돌린다).

**좌석을 손으로 적지 않는다.** `lib/select-seats.sh` 가 명부를 읽어 `SEATS` 를 만든다 (표준 호출 패턴 3번). 이 스킬은 좌석 목록을 코드에 박지 않는다 — 명부가 하나뿐이어야 제외 결정이 새지 않는다.

| 지정 | 프리셋 | 구성 (내장 시드) | 호출 |
| :--- | :--- | :--- | :--- |
| **기본 (미지정)** | `default` | `agy gemini-3.8-flash-medium` · `claude opus medium` · `claude sonnet medium` | 3 |
| "빠르게/가볍게" | `fast` | `agy gemini-3.8-flash-low` · `claude claude-haiku-4-5-20251001 low` | 2 |
| "다 불러/최대" | `max` | 기본 3석 + `agy gemini-3.7-flash-medium` + `agy gemini-3.6-flash-medium` | 5 |

두 에이전트(claude·agy)가 **어느 구성에서도 모두 배석한다** (소유자 결정 2026-09-15, 2026-10-06 개정). 한 에이전트를 통째로 빼지 않는다 — 특정 모델을 빼는 것과 에이전트를 빼는 것은 다른 결정이다. 명령을 실제로 돌리는 좌석(셸 좌석)은 claude·agy 둘뿐이므로 **셸 좌석 최소 2석** 조건은 두 에이전트를 모두 넣으면 충족된다. `select-seats.sh` 가 배석 누락·셸 좌석 부족을 표준오류로 경고한다.

🚫 **gemini CLI 는 좌석에서 빠졌다** (소유자 결정 2026-10-06 — 지원 종료). 명부의 `cli` 칸에 `"gemini"` 를 적으면 `select-seats.sh` 가 오류로 멈춘다. 되살리려면 소유자 결정이 필요하고, 그때 `select-seats.sh` 의 CLI 화이트리스트를 직접 고친다. agy 좌석의 `gemini-3.x-flash-*` 모델은 Antigravity CLI 가 돌리는 것이라 이 결정과 무관하다.

**agy 좌석을 항상 s1 로 먼저 띄운다** — 기동 경쟁에 가장 약한 좌석이라 앞에 세우고, 기동 직후(30초 내) 사망은 최대 3회 재시도한다 (`launch` 참조). agy 좌석이 여럿이면 좌석 간 3초 간격은 필수다.

### 명부 — 좌석을 어디서 읽나

`select-seats.sh` 는 아래 순서로 **먼저 찾은 하나만** 쓴다. 병합하지 않는다.

| # | 위치 | 쓰임 |
| :-- | :--- | :--- |
| 1 | `$ASK_FEEDBACK_SEATS` (파일 경로) | 한 회차만 다른 명부로 돌릴 때. 지정됐는데 파일이 없으면 오류로 멈춘다 |
| 2 | `<저장소>/.claude/skills/ask-feedback/seats.json` | 이 저장소 전용 명부. git 에 남아 언제 왜 바뀌었는지 추적된다 |
| 3 | `<저장소>/skills/ask-feedback/seats.json` | 스킬을 `skills/` 에 두는 저장소(nx-work-v3) 배치용 |
| 4 | `~/.claude/ask-feedback/seats.json` | 모든 저장소 공통 명부 |
| 5 | 내장 시드 (`select-seats.sh` 안) | 명부 파일이 하나도 없을 때 |

명부 파일이 있으면 **그 안의 좌석만** 쓴다. 양식은 `seats.example.json` 이다 — 복사해 `seats.json` 으로 쓴다. 그 파일의 `catalog` 에 쓸 수 있는 에이전트/모델 전체가 실측 근거와 함께 들어 있다 (claude 4 · agy 9). **`catalog` 는 참고용이고 좌석을 띄우지 않는다** — 실제로 도는 것은 `presets` 뿐이므로 `catalog` 에서 골라 `presets` 로 옮긴다. `_` 로 시작하는 키는 주석이라 프리셋으로 고를 수 없다. 리포트 첫 줄에 `select-seats.sh` 의 표준오류(`명부: … · 프리셋 … · N석`)를 그대로 옮겨 어느 명부로 돌았는지 남긴다.

명부에 `agy_allow`(glob 목록)를 두면 그 밖의 agy 모델은 빠진다 — 저장소마다 agy 좌석 범위를 좁힐 때 쓴다 (예: nx-work-v3 `["gemini-4-argon-*", "gemini-3.8-flash-*"]`). 쿼터 대체도 이 범위 안에서만 고른다.

🚫 **아래 모델은 명부에 적어도 빠진다** (`select-seats.sh` 내장 `DENY`). 되살리려면 소유자 결정이 필요하고, 그때 `DENY` 를 직접 고친다.

| 모델 | 근거 |
| :--- | :--- |
| `gpt-oss-120b-medium` | 소유자 2026-09-15 — 낸 의견이 대부분 기각. 효용 부족 |
| `claude-sonnet-4-6` (agy) | 소유자 2026-09-15 — 위와 같음. claude CLI 의 `sonnet` 별칭은 **다른 모델**이라 영향 없다 |
| `gemini-3.1-pro-*` (agy) | 소유자 2026-09-11 — 품질·효용 부족 |
| `claude-opus-4-6-thinking` (agy) | 480초 초과로 좌석 부적합 |
| `gemma-4-*` | 목록에 있어도 `ModelNotFoundError` |

### CLI 별 effort·thinking 제어

| CLI | effort | thinking | 주의 |
| :--- | :--- | :--- | :--- |
| claude | `--effort low\|medium` | `MAX_THINKING_TOKENS=0` 환경변수 | Fable 5 는 thinking 을 못 끈다. `< /dev/null` 필수 |
| agy | **모델 ID 접미사가 effort** (`-low`/`-medium`/`-high`). 접미사 없는 모델은 `--effort` 자체를 거부하므로 effort 칸을 비운다 | 없음 | `--effort` 값이 접미사와 다르면 CLI 가 거부하고 좌석이 조용히 0건이 된다. `select-seats.sh` 가 명부를 읽을 때 이 규약을 검사해 어긋나면 멈춘다 |

> 🚫 **하이쿠는 별칭 `haiku` 대신 정확한 ID(`claude-haiku-4-5-20251001`)를 쓴다.** 별칭이 Sonnet 을 돌린 실측이 있다. 좌석을 바꿀 때 `--output-format json` 의 `modelUsage` 로 실제 모델을 한 번 확인한다.

### agy 좌석 — 네 가지가 동시에 맞아야 한다

하나라도 어긋나면 **조용히 0건**이다.

| # | 조건 | 어기면 |
| :-- | :--- | :--- |
| 1 | `~/.gemini/antigravity-cli/settings.json` 에 `read_file(*)` + `command(*)` 허용 (사용자가 직접 넣는다 — 에이전트가 고치지 않고 `--dangerously-skip-permissions` 로 우회하지도 않는다) | 권한 자동 거부, 빈손 종료 |
| 2 | **`--sandbox` 를 주지 않는다** — 읽기 전용은 `--mode plan` 이 보장한다 | 셸이 막혀 `git` 조차 실패 |
| 3 | **`--add-dir <저장소>`** | cwd 가 `~` 라 "not a git repository" |
| 4 | **`--print-timeout "$((TMO + 30))s"`** — agy 기본 5m 가 TMO 보다 짧고, 만료되면 잘린 답을 내고 rc=0 으로 끝난다(agy 1.2.0 릴리스 노트). TMO 보다 30초 길게 줘 바깥 `with-timeout.sh` 가 먼저 끊게 한다 | 기본값이면 300초에 자체 종료. TMO 와 같거나 짧으면 잘린 답이 "수확"으로 집계된다 |

agy 모델 판정: `gemini-3.8-flash-*` 는 명령 실행·정답이라 agy 좌석의 기본이다. `claude-sonnet-4-6`·`gpt-oss-120b-medium`·`gemini-3.1-pro-*`·`claude-opus-4-6-thinking` 은 제외 대상이다 (「명부」 표). 즉 `agy models` 목록에서 좌석으로 쓸 수 있는 것은 `gemini-3.6/3.7/3.8-flash-{low,medium,high}` 뿐이다.

agy 에게 **의견만** 구할 때는 `ask-agy` 를 쓴다 (프롬프트에 내용을 담아 보내므로 위 조건이 필요 없다).

## 사전 요구사항

| 항목 | 확인 | 없으면 |
| :--- | :--- | :--- |
| `lib/with-timeout.sh` (동봉) | 스킬과 **같이** 복사 — 필수 | 타임아웃이 통째로 사라진다 |
| `lib/select-seats.sh` (동봉) | 스킬과 **같이** 복사 — 필수. 좌석 명부를 읽어 `SEATS` 를 만든다 | 좌석을 손으로 적게 되고 제외 결정이 샌다 |
| `lib/agy-quota.sh` (동봉) | 스킬과 **같이** 복사 — 필수. `select-seats.sh` 가 agy 좌석의 쿼터 대체·새 모델 알림에 쓴다 | 쿼터가 바닥난 agy 좌석이 그대로 앉아 본 실행에서 죽는다 |
| `lib/record-round.sh` · `lib/seat-score.sh` (동봉) | 스킬과 **같이** 복사 — 필수. 회차 성적 기록·집계 (4단계) | 좌석 편성을 고칠 데이터가 안 쌓인다 |
| `lib/resolve-model.sh` (동봉) | 선택 헬퍼 — 표준 호출 패턴은 쓰지 않는다 (CLI 별 모델 별칭 해석용) | 영향 없음 |
| CLI | CLI 마다 따로 `command -v <이름>` — 둘을 한 번에 넘기면 없는 이름은 출력에서 조용히 빠진다 | 없는 좌석은 빼고 돈다 |
| 읽기 전용 플래그 | claude `--permission-mode plan` · agy `--mode plan` | 좌석이 파일을 고칠 수 있다 |
| agy 권한 | `~/.gemini/antigravity-cli/settings.json` 에 `read_file(*)` + `command(*)` 허용 (「agy 좌석」 조건 1) | agy 좌석이 조용히 0건 |

- 🚫 `command -v timeout && TIMEOUT_CMD="timeout 75"` 패턴을 쓰지 않는다. 없는 머신에서 타임아웃이 조용히 사라지고, zsh 는 변수를 단어 분리하지 않는다. 반드시 `with-timeout.sh` 를 쓴다.
- **이 문서의 코드 블록·주석에는 셸 위치 매개변수(`$N` 꼴)와 달러-ARGUMENTS 치환자를 쓰지 않는다.** 슬래시 커맨드 로더가 안건의 단어로 치환해 코드를 오염시킨다.
- 스킬을 다른 프로젝트에 추가할 때 그 저장소의 배선을 함께 갱신하고, `WT` 경로를 그 저장소 배치에 맞춘다.

## 프리플라이트 — 그날 죽는 좌석을 미리 안다

**카나리아 전에 `select-seats.sh` 가 agy 쿼터를 이미 봤다.** `agy -p "/quota"`(모델 호출 없음)로 풀 잔량을 읽어, 바닥난 풀(잔량 5% 미만, `ASK_FEEDBACK_QUOTA_MIN`)의 agy 좌석이나 `agy models` 목록에서 사라진 모델을 같은 공급자의 잔량 있는 모델로 바꿔 앉힌다. 대체 후보는 명부의 `agy_allow`(있으면) 또는 명부에 적힌 agy 모델뿐이다 — 처음 보는 모델로는 자동으로 바꾸지 않는다. effort 는 같은 것, 없으면 낮은 것을 고른다. 바꾼 것은 표준오류 「명부」 줄에 `대체: 원래 → 대체 (사유)`, 못 바꿔 뺀 것은 `제외: … (대체 없음 …)` 로 남는다 — 리포트 「명부」 줄에 그대로 옮긴다. 처음 보는 agy 모델은 `⚠ 새 agy 모델` 로 한 번 알린다(본 목록 `~/.claude/ask-feedback/agy-models-seen.txt`) — 리포트에 옮기고, 좌석에 쓸지는 소유자가 정한다. 쿼터 조회가 실패하면 좌석을 그대로 두고 경고만 낸다. 끄려면 `ASK_FEEDBACK_NO_QUOTA=1`.

좌석 사망의 주원인은 실행 시점 환경(라우팅·권한·모델 응답 불가)이다. 본 실행 전에 좌석당 카나리아 1회로 **오늘의 생존**을 확인한다. 아래 「표준 호출 패턴」 전체를 `TMO=90` 으로, 2번 뒤에 `PROMPT="ok 라고만 답하라"` 를 덮어써 그대로 돌리고 (`launch` 만 떼면 좌석 변수가 없어 안 돈다), rc=0 이고 출력에 `ok` 가 있으면 생존이다 (CLI 경고 줄이 섞이므로 grep 으로 본다).

- 실패한 좌석은 같은 명령으로 1회 재시도. 그래도 실패면 **그 좌석을 빼고 돌리되 명부에 "프리플라이트 사망(사유)"를 적는다.** 조용히 빼지 않는다.
- 카나리아 통과가 본 실행 생존을 보장하지 않는다. 무거운 안건의 타임아웃은 안건을 쪼개거나 TMO 상향으로 대응한다.

## 표준 호출 패턴

```bash
SP=$(mktemp -d)   # ⚠ EXIT trap 으로 지우지 않는다 — 진행 확인과 리포트가 sN.out·sN.rc 를 읽는다.
cd "$(git rev-parse --show-toplevel)"   # WT 상대 경로·REPO·SESS_DIR 가 저장소 루트 기준이다 — 하위 디렉터리에서 시작하면 전 좌석 rc=127
WT=.claude/skills/ask-feedback/lib/with-timeout.sh
TMO=480
REPO=$(pwd)
# 0. 저장소 밖 부작용 대비 — 좌석이 셸로 claude -p 를 돌리면 ~/.claude/projects/ 에 세션 파일이 남는다.
#    실행 전 목록을 떠 두고 8번에서 대조한다. 폴더 이름은 저장소 절대 경로의 영숫자 외 문자를 '-' 로 바꾼 것.
SESS_DIR="$HOME/.claude/projects/$(printf '%s' "$REPO" | sed 's/[^A-Za-z0-9]/-/g')"
ls "$SESS_DIR" 2>/dev/null | grep '\.jsonl$' | sort > "$SP/sessions.before"

# 1. 안건 — 1단계 5칸 틀. 진단을 넣지 않는다.
AGENDA="목적: [사용자 표현 그대로]
대상: [저장소 안 경로]
범위: [볼 것] / 보지 않을 것: [..]
관점: [평가 기준. 없으면 사실 오류·실제 동작과의 불일치·누락]
제약: [이미 정해진 것 — 재론하지 마라]"

# 2. blind 프롬프트 — 전 좌석 동일
PROMPT="이 저장소(${REPO})에 대한 질의다.
직접 파일을 읽고 확인 명령을 실행해 본 뒤 답하라.

[안건]
${AGENDA}

규칙:
- 파일을 만들거나 수정하지 마라. 셸 리다이렉션(> 파일)·임시 스크립트 생성도 금지다. 출력 확인은 파이프로만 하라.
- claude·agy 로 모델을 호출하지 마라 (-p 실행 등). 실행하면 사용자의 세션 목록에 기록이 남는다. 옵션 확인은 --help 로만 하라. 불가피하면 claude 에는 --no-session-persistence 를 붙여라.
- 발견마다 반드시 이 셋을 써라: [무엇이 문제인가 / 어떻게 확인했는가(실행한 명령 또는 파일:줄번호) / 그래서 무슨 일이 벌어지는가]
- 확인 명령이나 파일 위치를 대지 못하는 발견은 쓰지 마라.
- 일반론을 쓰지 마라 (\"테스트를 늘려라\", \"문서를 개선해라\" 같은 것). 이 저장소에서 실제로 확인한 것만 써라.
- 한국어로. 발견 최대 5건, 각 5줄 이내. 서론 없이 발견부터."

# 3. 좌석 정의 — 명부에서 읽는다 ("id|CLI|모델|effort" 한 줄씩). 좌석을 여기 손으로 적지 않는다.
#    프리셋: default | fast | max. 표준오류로 어느 명부를 썼는지·무엇이 제외됐는지 나오므로
#    그 줄을 리포트 「명부」 줄에 옮긴다. rc=2 면 전 좌석이 제외된 것 — 명부를 고치기 전엔 돌지 않는다.
SEATS=$(sh .claude/skills/ask-feedback/lib/select-seats.sh default 2> "$SP/roster.log") || {
  cat "$SP/roster.log" >&2 ; echo "✖ 좌석 명부 해석 실패 — 중단한다" >&2 ; exit 1 ; }
cat "$SP/roster.log"
NSEAT=$(printf '%s\n' "$SEATS" | wc -l | tr -d ' ')

# 4. 좌석 하나를 읽기 전용으로 띄운다. 실패(rc≠0, ≠124) 시 같은 명령으로 재시도 —
#    기동 직후(30초 내) 사망은 최대 3회, 그 뒤 사망은 1회.
#    ⚠ 위치 매개변수를 쓰지 않는다 — 로더의 인자 치환이 망가뜨린다. 값은 SEAT_* 변수로 받는다.
#    ⚠ 폴백에서 --model 을 빼지 않는다 — agy 는 settings 기본 모델이 같은 모델이라 무의미하다.
seat_cmd() {
  case "$SEAT_CLI" in
    claude) MAX_THINKING_TOKENS=0 sh "$WT" "$TMO" claude --model "$SEAT_MODEL" --effort "$SEAT_EFFORT" \
              -p "$PROMPT" --permission-mode plan --no-session-persistence --output-format json < /dev/null ;;
    agy)    if [ -n "$SEAT_EFFORT" ]; then
              sh "$WT" "$TMO" agy --model "$SEAT_MODEL" --effort "$SEAT_EFFORT" --add-dir "$REPO" \
                -p "$PROMPT" --mode plan --print-timeout "$((TMO + 30))s" --output-format json
            else
              sh "$WT" "$TMO" agy --model "$SEAT_MODEL" --add-dir "$REPO" \
                -p "$PROMPT" --mode plan --print-timeout "$((TMO + 30))s" --output-format json
            fi ;;
    *) echo "✖ 알 수 없는 CLI: $SEAT_CLI" >&2 ; return 1 ;;
  esac
}
launch() {
  tries=0 ; start=$(date +%s)
  while : ; do
    t0=$(date +%s)
    seat_cmd > "$SP/$SEAT_ID.out" 2>&1 ; rc=$?
    el=$(( $(date +%s) - t0 ))
    tries=$(( tries + 1 ))
    [ "$rc" -eq 0 ] && break
    [ "$rc" -eq 124 ] && break
    if [ "$el" -lt 30 ]; then [ "$tries" -ge 3 ] && break ; else [ "$tries" -ge 2 ] && break ; fi
    echo "retry $tries (rc=$rc, ${el}s)" >> "$SP/$SEAT_ID.fb"
    sleep 3
  done
  echo "$(( $(date +%s) - start ))" > "$SP/$SEAT_ID.sec"
  echo "$rc" > "$SP/$SEAT_ID.rc"   # rc 는 마지막에 쓴다 — 진행 카운터가 이 파일 존재로 센다
}

# 5. 병렬 실행 — 단일 셸에서 돌릴 때의 형태. 에이전트 하네스에서는 좌석마다
#    개별 백그라운드 작업으로 띄운다 (아래 "진행 보고").
#    ⚠ `echo "$SEATS" | while` (서브셸이라 wait 이 못 봄) · `for seat in $SEATS`
#    (zsh 는 단어 분리를 안 해 5석이 1석으로 붕괴) 둘 다 쓰지 않는다.
for seat in $(printf '%s\n' "$SEATS"); do
  SEAT_ID=${seat%%|*} ; rest=${seat#*|}
  SEAT_CLI=${rest%%|*} ; rest=${rest#*|}
  SEAT_MODEL=${rest%%|*} ; SEAT_EFFORT=${rest#*|}
  launch &
  sleep 3   # ⚠ agy 좌석 둘을 같은 순간에 띄우면 하나가 기동 직후 죽는다 (간헐). 좌석 간 3초 간격
done
wait

# 6. 좌석별 수확 상태 — 줄 수가 요청한 좌석 수와 같아야 한다.
for seat in $(printf '%s\n' "$SEATS"); do
  id=${seat%%|*} ; rest=${seat#*|} ; cli=${rest%%|*} ; rest=${rest#*|} ; model=${rest%%|*}
  rc=$(cat "$SP/$id.rc" 2>/dev/null)
  fb=$([ -f "$SP/$id.fb" ] && echo " (재시도 $(wc -l < "$SP/$id.fb" | tr -d ' ')회)" || true)
  case "$rc" in
    0)   note="수확" ;;
    124) note="타임아웃(${TMO}초)" ;;
    *)   note="실패 rc=$rc" ;;
  esac
  printf '%-4s %-7s %-24s %s %ss%s\n' "$id" "$cli" "$model" "$note" "$(cat "$SP/$id.sec" 2>/dev/null)" "$fb"
done

# 7. 수확 — 좌석별 원문(sN.txt)과 실제 모델 ID(sN.model). CLI 마다 JSON 모양이 다르다.
#    claude: result + modelUsage 키 /
#    agy: response 만 — 모델 필드가 없다. agy 는 정확한 ID 만 받고 모르는 ID 는 거부하므로 요청 ID 가 실제 모델이다.
SP="$SP" SEATS="$SEATS" python3 - <<'PY'
import json, os, re
sp = os.environ["SP"]
for line in os.environ["SEATS"].splitlines():
    sid, cli, model, effort = (line.split("|") + [""] * 4)[:4]
    path = os.path.join(sp, sid + ".out")
    raw = open(path, errors="replace").read() if os.path.exists(path) else ""
    text, actual = raw, "?"
    d = None
    for m in re.finditer(r"(?m)^\{", raw):   # CLI 경고 줄에도 '{' 가 섞인다 — 줄 머리의 '{' 만 JSON 후보로 본다
        try:
            d = json.JSONDecoder().raw_decode(raw[m.start():])[0]
            break
        except ValueError:
            continue
    if isinstance(d, dict):   # JSON 이 없으면(사망·중단) 원문을 그대로 둔다
        if cli == "claude":
            text, actual = d.get("result", ""), ",".join(d.get("modelUsage", {})) or "?"
        elif cli == "agy":
            text, actual = d.get("response", ""), model
    open(os.path.join(sp, sid + ".txt"), "w").write(text)
    open(os.path.join(sp, sid + ".model"), "w").write(actual)
    print(f"{sid:4} {cli:7} 요청={model:24} 실제={actual}")
PY

# 8. 좌석 부작용 점검 — 좌석 실행 중 새로 생긴 claude 세션 파일. 0 이어야 한다.
#    0번 목록과의 차집합으로 센다 — 실행 중 계속 쓰이는 기존 세션(요청자 자신 등)은 잡히지 않는다.
ls "$SESS_DIR" 2>/dev/null | grep '\.jsonl$' | sort | comm -13 "$SP/sessions.before" - > "$SP/sessions.new"
SESS_DIR="$SESS_DIR" SP="$SP" python3 - <<'PY'
import json, os
sd, sp = os.environ["SESS_DIR"], os.environ["SP"]
new = open(os.path.join(sp, "sessions.new")).read().split()
for name in new:
    first = ""
    for l in open(os.path.join(sd, name), errors="replace"):
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if d.get("type") == "user":
            first = str(d["message"].get("content"))[:60]
            break
    print("새 세션", name[:8], repr(first))
print("좌석 실행 중 생긴 세션 파일:", len(new), "개")
PY
```

**호출 뒤 부작용이 없는지 두 곳을 확인한다.** plan 모드는 셸 명령의 부작용을 막지 못한다.
- **저장소** — `git status --porcelain` 이 비어 있어야 한다 (2026-09-11 실측: 좌석이 `stdout.txt`·`test_zombie.sh` 등 4개를 워크스페이스 루트에 남김).
- **claude 세션 폴더** — 8번 출력이 0 이어야 한다. 이 폴더는 저장소 밖이라 `git status` 에 안 잡힌다 (2026-09-11 실측: 좌석이 확인 명령으로 돌린 `claude -p "hi"` 류 호출이 세션 13개를 남겨 사용자 세션 목록을 오염). 좌석 본체는 `--no-session-persistence` 로 남지 않는다.

무언가 생겼으면 내용을 확인해 좌석 산출물인지 가리고, 리포트 명부에 어느 회차에서 무엇이 생겼는지 적는다.
- 저장소 untracked — 좌석 산출물이면 지운다.
- 세션 파일 — 8번이 찍은 첫 프롬프트가 좌석의 확인 명령과 맞는지 본다. 같은 시간대에 사용자가 연 다른 세션도 잡힐 수 있으므로 **목록만 보고 지우지 않는다.** 삭제는 사용자 승인 후에 하고, `<id>.jsonl` 과 `~/.claude/session-env/<id>/` 를 함께 지운다.

## 진행 보고 — 띄워 놓고 침묵하지 않는다

- **좌석마다 개별 백그라운드 작업으로 띄운다** (Claude Code: 좌석당 Bash `run_in_background` 1회). ⚠ CLI 명령만 떼어 담으면 `sN.rc` 가 안 생겨 수확 카운터가 영원히 0 이다. 좌석당 `launch` 전체(또는 `... > sN.out 2>&1; echo "$?" > sN.rc`)를 담는다.
- 좌석이 끝날 때마다 통지가 오므로, 매 통지마다 한 줄 보고한다: "수확 2/4석 (s1·s4 완료, 경과 90초)". 끝난 좌석 수는 `ls "$SP" | grep -c '\.rc$'` (zsh 는 `*.rc` 가 하나도 없으면 `no matches found` 로 깨진다).
- 개별 백그라운드가 없는 환경에서는 전경으로 돌리되 **60초 조각으로 나눠 기다린다.** 아래 한 줄이 한 조각이다 — 좌석이 다 끝날 때까지 반복 호출하고, 호출이 돌아올 때마다 보고한다. rc=124 는 조각 만료(아직 대기 중)이고 좌석 타임아웃이 아니다 (`$NSEAT` 는 3번이 센 좌석 수):
  ```bash
  sh "$WT" 60 sh -c "while [ \$(ls '$SP'/*.rc 2>/dev/null | wc -l) -lt $NSEAT ]; do sleep 5; done"
  ```
- `$SP` 는 리포트를 낸 뒤 `rm -rf` 로 정리한다.

## 보고 형식

좌석 원문을 이어붙이지 않는다. 판정·처리를 마친 뒤 아래 형식으로 한 번 보고한다.

```
## 피드백 평가 — <안건>
요청: 왜 묻나 <…> · 무엇을 보나 <경로> · 어디까지 <…> · 기준 <…> · 이미 정한 것 <…>   (1단계와 같은 쉬운 말)
명부: <select-seats.sh 표준오류 한 줄 그대로>

| 좌석 | CLI | 실제 모델 | effort | 결과 | 소요 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| s1 | agy | gemini-3.8-flash-medium | medium | 수확 | 209s |
| s2 | claude | claude-opus-5 | medium | 수확 | 236s |
| s3 | claude | claude-sonnet-5 | medium | 수확 | 150s |

좌석 부작용: 저장소 untracked N개 · 새 세션 파일 N개 (0이 아니면 목록)

### 실질 이슈
| # | 의견 (유사 의견 묶음) | 제기 좌석 | 판정 | 사유 · 확인 근거 | 처리 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| A | <대상>: <주장> | claude-opus-5 · gemini-3.8-flash-medium | 🟢 | `<명령>` → <출력> | 반영 (`파일:줄`) |
| B | <대상>: <주장> | claude-opus-5 | 🔴 | 반증: `<명령>` → <출력> | — |
| C | <대상>: <주장> | gemini-3.8-flash-medium | 🟡 | <시도한 확인 / 트레이드오프> | 사용자 결정 |

판정: 🟢 수용 · 🔴 기각 · 🟡 판정 보류

정합성 지적: N건 반영 (`<커밋 또는 파일>`)

### 반영함
- A — <무엇을 바꿨나> · 검증: `<명령>` → <출력>

### 사용자 결정 필요
- C — 쟁점 · 확인된 사실 · 선택지와 트레이드오프

### 좌석 성적
이번 회차: s1 수용 1·기각 3·신규 1 · s2 수용 2·기각 0·신규 2 · … | 신규 N / 반향 M

<seat-score.sh 출력의 누계 표 — 🔴 가 있으면 「사용자 결정 필요」 에 탈락 후보로 올린다>
```

- **표에는 실질 이슈만 싣는다.** 정합성 묶음 중 수용·반영한 것은 "정합성 지적: N건 반영" 한 줄로 끝내고 내용을 나열하지 않는다. 정합성 묶음이라도 기각(반박)했거나 사용자 결정이 필요하면 표에 싣는다. 「반영함」 절도 실질 이슈만 적는다.
- 표의 판정 칸은 이모지만 쓰고(🟢 수용 · 🔴 기각 · 🟡 판정 보류) 표 아래에 범례 한 줄을 둔다. 제기 좌석 칸은 실제 모델 ID 만 — 좌석 번호는 좌석 표에만 쓴다.
- 좌석 표에는 **사망·타임아웃 좌석도 사유와 함께** 싣는다. 조용히 빼면 4석 결과를 5석 결과로 착각한다.
- 기각을 보고에서 빼지 않는다. 좌석 성적은 좌석 구성을 고치는 데이터다. 이번 회차 성적은 4단계에서 **장부에 그대로 기록한다** — 보고에만 적고 기록을 빼면 다음 회차가 같은 자리에서 시작한다.
- **반향** = 사용자 지시에 이미 있던 내용의 재진술. 신규가 거의 없으면 "이번 피드백은 벌어준 것이 없다"고 쓴다.
- 판정 보류가 없고 반영도 없으면 "사용자 결정 필요" 절을 생략한다.

### effort 되돌림 판정

effort 하향(2026-09-11)은 속도·비용을 위한 것이고 발견 품질에 미치는 영향은 미확인이다. 실전 회차마다 좌석 성적을 4단계에서 장부에 적고(`seat-score.sh` 의 점수·신규율로 본다), 셸 좌석(claude·agy)이 명령을 안 돌리고 파일 정독만 했거나 수용이 이전 회차 대비 확연히 줄면 그 좌석의 effort 를 한 단계 올려 다음 회차를 돈다. 판정 근거는 nx-work-v3 `memory/topics/` 에 남긴다. 첫 대조(2026-09-11, 1회): claude opus 462s→236s·2.47→1.57달러·발견 5→4, gemini 변화 없음. (agy gemini-3.1-pro 는 이후 제외돼 대조 무의미.)

## 흔한 실패

| 실패 | 교정 |
| :--- | :--- |
| 5칸을 사용자에게 좌석용 문구 그대로 보여줌 | 쉬운 말로 다시 쓴다. 칸 이름도 일상어로 (1단계) |
| 상세화하면서 내 진단을 써 넣음 | 상세화는 목적·대상·범위·관점·제약 5칸까지. 결론을 넣지 않는다 |
| 파일 내용을 프롬프트에 붙여넣음 | 경로만 주고 직접 읽게 한다 |
| "3석이 동의했으므로 확실하다" | 표를 세지 않는다 |
| 좌석 주장을 확인 없이 수용 | 내가 명령·파일·문서로 확인한 것만 수용이다 |
| 외부 스펙 주장을 기억으로 판정 | Context7 → 공식 매뉴얼 → `--help` 로 확인하고 출처를 사유에 적는다 |
| 판정 보류 칸에 좌석 근거만 인용 | 무엇을 시도했는지가 사유다 |
| 설계·범위를 바꾸는 수용을 바로 반영 | 당연 조건 ③ 에 걸린다. 사용자 결정으로 올린다 |
| 질문 안건인데 수정까지 해버림 | 질문 안건은 판정까지만 |
| 좌석 표에 별칭(`opus`·`sonnet`)만 적음 | 7번 수확의 실제 모델 ID 를 적는다 |
| 좌석 실행을 전경 한 방으로 돌려 8분 침묵 | 좌석마다 백그라운드, 끝날 때마다 "수확 N/$NSEAT석" |
| 좌석이 죽은 뒤에야 8분 날린 것을 앎 | 프리플라이트 카나리아 |
| 타임아웃을 75초로 잡아 전원 미완 | 480초 |
| `command -v timeout` 패턴을 다시 씀 | `with-timeout.sh` |
| agy 좌석 둘을 같은 순간에 띄움 | 간헐 기동 사망(`Agent execution terminated due to error`, 5초 내). 좌석 간 3초 간격 + 30초 내 사망은 3회 재시도 |
| 제외된 모델(`gpt-oss-120b-medium`·`claude-sonnet-4-6`·`gemini-3.1-pro-*`)을 좌석에 넣음 | 소유자 제외 결정. `select-seats.sh` 의 `DENY` 가 잡아 자동으로 뺀다 — 좌석을 손으로 적었다는 뜻이다 |
| 좌석을 `SEATS="s1|..."` 로 손으로 적음 | 명부가 둘이 되어 제외 결정이 샌다. `select-seats.sh` 출력을 쓴다 |
| 한 에이전트(claude·agy)를 통째로 빼고 돎 | 모델을 빼는 것과 에이전트를 빼는 것은 다른 결정이다. 둘 모두 배석시킨다 |
| 명부에 `cli: "gemini"` 좌석을 넣음 | 2026-10-06 소유자 결정으로 빠졌다. `select-seats.sh` 가 오류로 멈춘다 |
| 보고만 내고 4단계 기록을 건너뜀 | 다음 회차가 같은 자리에서 시작한다. `record-round.sh` 로 회차를 남긴다 |
| 장부에 좌석 모델을 별칭(`opus`·`sonnet`)으로 적음 | 같은 모델이 둘로 갈려 표본이 안 찬다. 실제 모델 ID 로 적는다 |
| 사망·타임아웃 좌석을 장부에서 뺌 | 죽은 좌석이 장부에서 무결점으로 보인다. 0 으로 채워 넣는다 |
| `seat-score.sh` 의 🔴 를 보고 좌석을 바로 뺌 | 판정은 제안이다. 탈락 후보로 올려 사용자 승인을 받고 `seats.json` 의 `deny` 에 넣는다 |
| agy 폴백에서 `--model` 을 뺌 | settings 기본 모델이 같아 무의미. 같은 명령 재시도 |
| agy 좌석이 0건인데 "의견 없음"으로 읽음 | 침묵은 설정 미비다. 네 조건을 확인한다 |
| agy 를 `--sandbox` 로 띄움 | 셸이 막힌다. 읽기 전용은 `--mode plan` |
| agy `--print-timeout` 을 TMO 와 같게 줌 | 만료 시 잘린 답을 rc=0 으로 내 "수확"으로 오집계된다. TMO+30초로 줘 바깥 타임아웃(rc=124)이 먼저 끊게 한다 |
| 수확 줄 수가 좌석 수보다 적은데 넘어감 | 루프 붕괴다. 좌석 수를 센다 |
| 사망 좌석을 리포트에서 뺌 | 사망 수와 사유를 적는다 |
| 실행 뒤 `git status` 를 안 봄 | plan 모드도 `> 파일` 은 막지 못한다. untracked 를 확인·정리한다 |
| 좌석이 확인 명령으로 `claude -p` 를 옵션 없이 돌림 | 사용자 세션 목록에 hi·test 같은 세션이 쌓인다 (저장소 밖이라 `git status` 에 안 잡힌다). 프롬프트 규칙으로 막고 8번 점검으로 잡는다 |

## 근거 (<작업 기록 경로>/memory/facts/)

`agy-gpt-oss-requires-effort-medium` · `council-seat-effort-thinking-controls` · `agy-headless-seat-three-conditions` · `ask-council-zsh-seat-collapse` · `claude-haiku-alias-runs-sonnet` · `zsh-no-word-splitting-in-args` · `ask-council-design-evidence`(blind 실측·gpt-oss 오진 이력·역이식 이력)
