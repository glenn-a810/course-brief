"""한글 주소 → 로마자 표기(국어의 로마자 표기법 축약판).

CourseBrief 는 EN/JP 화면에서도 주소를 로마자로 보여 준다(`master.address` 의 기존 번역과 같은 방식).
도로명·지번을 새로 넣으면서 그 두 값의 로마자 표기가 필요해, 규칙을 이 파일 한 곳에 모았다.

- 음절 단위 표기 + 받침/첫소리 동화(ㄴㄹ→ll, ㄱㄷㅂ+ㄴㅁ→ng/n/m)만 적용한다.
- 도로명 접미사(로·길·대로)는 앞 음절과 붙여 `Inje-ro` 처럼 하이픈으로 잇는다.
- 행정 접미사(도·시·군·구·읍·면·동·리)는 `-do` `-si` 처럼 붙인다.
- 지번의 `산` 은 `San`, 번지는 숫자 그대로 둔다.
"""

INITIAL = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
MEDIAL = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
FINAL = ["", "k", "k", "ks", "n", "nj", "nh", "t", "l", "lk", "lm", "lb", "ls", "lt", "lp", "lh", "m", "p", "ps", "t", "t", "ng", "t", "t", "k", "t", "p", "h"]

# 받침이 뒤 첫소리와 만날 때 바뀌는 소리
NASAL = {"k": "ng", "t": "n", "p": "m"}


def _decompose(ch: str):
    code = ord(ch) - 0xAC00
    if code < 0 or code > 11171:
        return None
    return code // 588, (code % 588) // 28, code % 28


def romanize_word(word: str) -> str:
    """한 단어(공백 없음)를 로마자로. 한글이 아닌 글자는 그대로 둔다."""
    out = []
    chars = list(word)
    for i, ch in enumerate(chars):
        dec = _decompose(ch)
        if dec is None:
            out.append(ch)
            continue
        li, mi, fi = dec
        ini = INITIAL[li]
        med = MEDIAL[mi]
        fin = FINAL[fi]
        # 앞 음절 받침 + 이 음절 첫소리 동화
        if out and i > 0:
            prev = _decompose(chars[i - 1])
            if prev:
                pf = FINAL[prev[2]]
                if pf and li != 11:  # ㅇ 첫소리는 동화 없음
                    if pf == "n" and ini == "r":
                        # ㄴ+ㄹ → ll : 앞 음절 받침을 l 로 바꾸고 이 음절도 l
                        out[-1] = out[-1][:-len(pf)] + "l"
                        ini = "l"
                    elif pf in ("l",) and ini == "n":
                        out[-1] = out[-1][:-1] + "l"
                        ini = "l"
                    elif pf in NASAL and ini in ("n", "m"):
                        out[-1] = out[-1][:-len(pf)] + NASAL[pf]
                    elif pf == "l" and ini == "r":
                        ini = "l"
                # ㄹ 받침 + 모음 첫소리 → r
                if pf == "l" and ini == "":
                    out[-1] = out[-1][:-1] + "r"
        if fin == "l" and i + 1 < len(chars):
            nxt = _decompose(chars[i + 1])
            if nxt and INITIAL[nxt[0]] == "" and FINAL[nxt[2]] == "":
                # 설악 → seorak : ㄹ 받침 뒤 모음은 r
                out.append(ini + med + "r" if fin else ini + med)
                continue
        out.append(ini + med + fin)
    return "".join(out)


SUFFIX_DO = (("대로", "daero"), ("로", "ro"), ("길", "gil"))

# 공식 영문 표기가 정해진 광역 명칭은 그대로 쓴다(기존 번역과 같은 결)
SPECIAL = {
    "전남광주통합특별시": "Jeonnam-Gwangju Integrated Special City",
    "전남광주통합": "Jeonnam-Gwangju",
    "제주특별자치도": "Jeju Special Self-Governing Province",
    "강원특별자치도": "Gangwon Special Self-Governing Province",
    "전북특별자치도": "Jeonbuk Special Self-Governing Province",
    "세종특별자치시": "Sejong Special Self-Governing City",
}


def romanize_token(tok: str) -> str:
    """주소 한 토큰(도로명·지명)을 로마자로 바꾸고 첫 글자를 대문자로."""
    if not tok:
        return ""
    if tok == "산":
        return "San"
    if tok in SPECIAL:
        return SPECIAL[tok]
    if tok.startswith("산") and tok[1:2].isdigit():
        return "San " + tok[1:]
    for suf, rom in SUFFIX_DO:
        if tok.endswith(suf) and len(tok) > len(suf):
            stem = romanize_word(tok[: len(tok) - len(suf)])
            head = stem[:1].upper() + stem[1:]
            return head + ("-" + rom if rom else "")
    # 행정 접미사는 하이픈으로 잇는다: 경기도→Gyeonggi-do
    for suf, rom in (("특별자치도", "do"), ("특별시", ""), ("광역시", ""), ("자치도", "do"), ("자치시", "si"), ("도", "do"), ("시", "si"), ("군", "gun"), ("구", "gu"), ("읍", "eup"), ("면", "myeon"), ("동", "dong"), ("리", "ri"), ("가", "ga")):
        if tok.endswith(suf) and len(tok) > len(suf):
            stem = romanize_word(tok[: len(tok) - len(suf)])
            head = stem[:1].upper() + stem[1:]
            return head + ("-" + rom if rom else "")
    r = romanize_word(tok)
    return r[:1].upper() + r[1:] + ("" if not r else "")


def romanize_address(addr: str) -> str:
    """주소 전체. '…로 171번길 100' 처럼 번길이 붙은 형태도 자연스럽게 잇는다."""
    if not addr:
        return ""
    out = []
    tokens = addr.split()
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.isdigit() and i + 1 < len(tokens) and tokens[i + 1].endswith("번길") and tokens[i + 1].startswith("번"):
            out.append(tok + "beon-gil")
            i += 1
            continue
        m = None
        if tok.endswith("번길") and len(tok) > 2 and tok[:-2].isdigit():
            out.append(tok[:-2] + "beon-gil")
            i += 1
            continue
        if tok.endswith("번로") and len(tok) > 2 and tok[:-2].isdigit():
            out.append(tok[:-2] + "beon-ro")
            i += 1
            continue
        out.append(romanize_token(tok))
        i += 1
    return " ".join(out)


if __name__ == "__main__":
    import sys
    for a in sys.argv[1:]:
        print(a, "→", romanize_address(a))
