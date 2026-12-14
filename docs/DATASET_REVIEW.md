# ExaMind-Dataset — audit

**Dataset:** AlphaExaAI/ExaMind-Dataset · `examind_full_dataset.jsonl` · 423,980,400 bytes · 569,193 rows · Apache-2.0 · HF commit `2213100`

**Command behind every number here:**

```bash
python scripts/audit_dataset.py --data examind_full_dataset.jsonl   # 24 s on one CPU core
```

## What holds up

- 569,193 rows, **0 broken JSON lines**.
- **0 exact duplicate instructions.**
- Task mix matches the dataset card: 17 task types; debugging 17.8%, math 16.7%, coding 14.7%, agents 9.4%, architecture 9.1%.
- Every row carries `task_type`, `difficulty` and `teacher_reasoning`. No empty outputs.
- One file, one licence, no gated access.

## What does not hold up

| # | Finding | Number |
|---|---|---|
| 1 | **Template repetition.** Replace digits with N and the rows collapse onto a few thousand patterns. `Calculate: N + N` appears 5,555 times. | 414,419 rows = **72.8%** on 40,632 templates |
| 2 | **Code in the wrong language.** The same JavaScript body (`function x(data) { // Input validation ... }`) sits under a Rust, Java, C++, Go or C# prompt. C++ **86.1%**, C# **65.4%**, TypeScript and Java **59.2%**. | **~35%** of 83,479 coding rows |
| 3 | **Security labels contradict their own CVSS.** "Critical (CVSS 6.5)", "Medium (CVSS 9.5)". | 18,238 of 27,226 = **67.0%** |
| 4 | **35 languages on the card, English in the answers.** Rows tagged Hindi, Arabic, Japanese, Greek, Russian and nine more contain no character of that script. | about **87%** for 13 non-Latin languages |
| 5 | **Math slips.** "Train A travels at 302 km ... combined speed = 1070 km/h". "Convert 193 to base 4" answered `3001` marked base 8. "198 cookies / 5 people = 39.60 cookies". | found by reading samples |
| 6 | **Schema drift.** 151,624 rows (26.6%) have no `is_examind` field. | 2 schemas |
| 7 | **No datasheet.** No source, no generator version, no dedup method, no train/val split, no PII check, no evaluation. | - |

## What this means

A model trained on this file learns the template, not the skill. An evaluation run on it measures the template too.

## Fix order, cheapest first

| Step | Cost | Rows affected | Action |
|---|---|---|---|
| 1 | minutes | 18,238 | Drop or relabel security rows whose severity word fights the CVSS number |
| 2 | minutes | ~42,000 | Drop non-Latin rows whose answer is English only |
| 3 | minutes | ~30,000 | Drop coding rows whose body does not match the stated language |
| 4 | hours | 83,479 | Regenerate coding rows with a per-language template and a syntax check per language |
| 5 | hours | ~414,000 | Collapse templates: keep a few seeds per template, not thousands of digit swaps |
| 6 | hours | all | Write the datasheet: source, generator, filters, split, licence review |

Steps 1 to 3 keep about 82% of the file and remove every finding we can prove by rule. Steps 4 to 6 make the dataset worth citing.

## Reproduce the audit

The script is `scripts/audit_dataset.py`. It reads one file, prints every number above, and needs no GPU.
