#!/usr/bin/env python3
"""data/source 반영분을 data/v29 산출물(구장 JSON·index)에 그대로 옮긴다.

build_data_split 전체 재생성은 다른 스크립트가 붙인 파생 필드(parsed_cancel 등)를 지우므로,
이 패스에서 바꾼 구장만 골라 fee·i18n.fee·index.green_fee 를 갱신한다.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "source", "golf_courses_all_v29.json")
V29 = os.path.join(ROOT, "data", "v29")

IDS = [
    "kr-golf-0001", "kr-golf-0008", "kr-golf-0010", "kr-golf-0018", "kr-golf-0022", "kr-golf-0063",
    "kr-golf-0065", "kr-golf-0081", "kr-golf-0096", "kr-golf-0098", "kr-golf-0121", "kr-golf-0126",
    "kr-golf-0127", "kr-golf-0133", "kr-golf-0134", "kr-golf-0142", "kr-golf-0144", "kr-golf-0162",
    "kr-golf-0192", "kr-golf-0196", "kr-golf-0199", "kr-golf-0205", "kr-golf-0194", "kr-golf-0214", "kr-golf-0218", "kr-golf-0220",
    "kr-golf-0244", "kr-golf-0441", "kr-golf-0501", "kr-golf-0506",
]
FEE_KEYS = ("weekday", "weekend", "weekday_text", "weekend_text", "basis", "as_of",
            "source_url", "note", "checked_at", "sources", "official_green_evidence")

data = json.load(open(SRC, encoding="utf-8"))
by = {c["course_id"]: c for c in data["courses"]}

for cid in IDS:
    src = by[cid]
    fp = os.path.join(V29, "courses", f"{cid}.json")
    c = json.load(open(fp, encoding="utf-8"))
    for s_key, d_key in (("fee", "fee"),):
        for k in FEE_KEYS:
            if k in src[s_key]:
                c[d_key][k] = src[s_key][k]
    c.setdefault("i18n", {})
    for lang in ("en", "jp"):
        blk = (src.get("i18n", {}).get(lang) or {}).get("fee") or {}
        tgt = c["i18n"].setdefault(lang, {}).setdefault("fee", {})
        for k in ("weekday_text", "weekend_text", "basis", "note"):
            if k in blk:
                tgt[k] = blk[k]
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
        f.write("\n")

idx_p = os.path.join(V29, "index.json")
idx = json.load(open(idx_p, encoding="utf-8"))
for item in idx["courses"]:
    if item["id"] in IDS:
        f = by[item["id"]]["fee"]
        item["green_fee"] = {
            "weekday": f["weekday"], "weekend": f["weekend"],
            "basis": "official", "as_of": f["as_of"],
        }
with open(idx_p, "w", encoding="utf-8") as f:
    json.dump(idx, f, ensure_ascii=False, separators=(",", ":"))
print("v29 반영", len(IDS), "곳")
