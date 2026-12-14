"""Measure an instruction dataset. No GPU, one pass over the file.

    python scripts/audit_dataset.py --data examind_full_dataset.jsonl

Every number printed here can be checked again with the same command.
"""
import argparse, collections, json, re

p = argparse.ArgumentParser()
p.add_argument("--data", required=True)
a = p.parse_args()

rows, bad = [], 0
for line in open(a.data, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    try:
        rows.append(json.loads(line))
    except json.JSONDecodeError:
        bad += 1
n = len(rows)
print(f"rows {n}  bad_json {bad}")

tasks = collections.Counter(r.get("task_type") for r in rows)
print("task_types", len(tasks), dict(tasks.most_common(5)))

keys = collections.Counter(tuple(sorted(r)) for r in rows)
print("field_schemas", len(keys))
for k, c in keys.most_common():
    print(f"  {c} rows: {', '.join(k)}")

exact = collections.Counter(r.get("instruction") for r in rows)
print("exact_duplicate_rows", sum(c - 1 for c in exact.values() if c > 1))

tmpl = collections.Counter(re.sub(r"\d+", "N", re.sub(r"^\[[^\]]+\]\s*", "", r.get("instruction", ""))) for r in rows)
rep = sum(c for c in tmpl.values() if c > 1)
print(f"near_duplicate_rows {rep} ({100*rep/max(1,n):.1f}%)  templates {sum(1 for c in tmpl.values() if c > 1)}")
for t, c in tmpl.most_common(3):
    print(f"  x{c} {t[:80]}")

js = re.compile(r"function \w+\(data\) \{|// Input validation")
langs = ["Rust", "Java", "C#", "C++", "Python", "JavaScript", "TypeScript", "Go"]
tot, bad_body = collections.Counter(), collections.Counter()
for r in rows:
    if r.get("task_type") != "coding":
        continue
    ins = r.get("instruction", "")
    for lang in langs:
        if f"in {lang} " in ins or f"in {lang}." in ins:
            tot[lang] += 1
            if js.search(r.get("output", "")):
                bad_body[lang] += 1
            break
print("coding_body_matches_language:")
for k, c in tot.most_common():
    print(f"  {k:11s} {c:6d} rows, {bad_body[k]:6d} generic ({100*bad_body[k]/c:.1f}%)")

cv = mism = 0
for r in rows:
    if r.get("task_type") != "security":
        continue
    ins = r.get("instruction", "")
    m = re.search(r"CVSS (\d+(?:\.\d+)?)", ins)
    s = re.search(r"\b(Critical|High|Medium|Low)\b", ins)
    if not (m and s):
        continue
    cv += 1
    v = float(m.group(1))
    real = "Critical" if v >= 9 else "High" if v >= 7 else "Medium" if v >= 4 else "Low"
    mism += real != s.group(1)
print(f"security_cvss {cv}  severity_mismatch {mism} ({100*mism/max(1,cv):.1f}%)")

scripts = {"Arabic": "\u0600-\u06FF", "Persian": "\u0600-\u06FF", "Urdu": "\u0600-\u06FF",
           "Hebrew": "\u0590-\u05FF", "Hindi": "\u0900-\u097F", "Bengali": "\u0980-\u09FF",
           "Greek": "\u0370-\u03FF", "Russian": "\u0400-\u04FF", "Ukrainian": "\u0400-\u04FF",
           "Chinese": "\u4E00-\u9FFF", "Japanese": "\u3040-\u30FF\u4E00-\u9FFF",
           "Korean": "\uAC00-\uD7AF", "Thai": "\u0E00-\u0E7F"}
tot_l = collections.Counter()
eng = collections.Counter()
for r in rows:
    m = re.match(r"^\[([A-Za-z ]{3,20})\]", r.get("instruction", "").strip())
    if not m or m.group(1) not in scripts:
        continue
    lang = m.group(1)
    tot_l[lang] += 1
    if not re.search("[" + scripts[lang] + "]", r.get("instruction", "") + r.get("output", "")):
        eng[lang] += 1
print("multilingual_rows_without_target_script:")
for k, c in tot_l.most_common():
    print(f"  {k:10s} {c:5d} rows, {eng[k]:5d} English only ({100*eng[k]/c:.1f}%)")
