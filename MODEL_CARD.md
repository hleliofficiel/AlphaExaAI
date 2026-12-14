# ExaMind — Model Card

**AlphaExaAI/ExaMind** · 7.6B code and chat model · Apache-2.0 · runs on one 24 GB GPU

> An open code model you can run, fine-tune and check yourself — on one rented GPU, not a cluster you do not have.

## 1. Summary

ExaMind is a fine-tune of **Qwen2.5-Coder-7B-Instruct** (7.62B parameters) with open weights under Apache-2.0. It is built for code generation, code explanation and multi-step debugging in chat format.

| Field | Value |
|---|---|
| Base | Qwen2.5-Coder-7B-Instruct |
| Parameters | 7.62B |
| Weights | 30.5 GB safetensors, bf16 |
| License | Apache-2.0, commercial use allowed |
| Context | 32K native; more needs RoPE scaling and a test |
| Memory | ~16 GB at 4-bit, ~20 GB in bf16 on a 24 GB card |
| Release | v1-beta |

## 2. Why this model exists

Most open code models are small and weak, or strong and impossible to run. ExaMind sits in the middle:

- **It fits.** One 24 GB GPU. No 8xH100 node.
- **It adapts.** `src/finetune_lora.py` fine-tunes it on your data with QLoRA on that same card.
- **It is checkable.** Small tested files. The training loop runs on a CPU in ten seconds.
- **The gap is printed.** Every unmeasured number is marked, and the plan to measure it is costed.

This is the model a student, a startup or a small lab can hold and improve. That is the niche we defend.

## 3. Good at / where it stops

**Good at:** writing functions from a description; explaining code and pointing at the bug; rewriting code in another style or library; 32K-context single-module work; offline use; one-run fine-tuning on private data.

**Stops at:** frontier work — do not compare it to 70B+ or closed APIs; long multi-file agent runs (tool calling is prompt-driven, not trained here); non-English (untested); context above 32K (untested); safety filtering (none added).

## 4. Run it

The load-and-chat snippet is in the [README](README.md). Fine-tune it:

```bash
pip install -r requirements.txt
python src/finetune_lora.py --data data/samples.jsonl --qlora --out out/adapter
python src/infer.py --adapter out/adapter --qlora --prompt "What is a 404?"
```

## 5. Evidence

| Item | Status | Source |
|---|---|---|
| Weights, 30.5 GB | Released | Hugging Face, byte count checked |
| Loss 2.809 to 0.102, 300 steps | Measured | `python src/train_tiny.py --steps 300` |
| 4 tests | Passing | `pytest tests/test_pipeline.py` |
| QLoRA script | Written, not run | no GPU on the build machine |
| HumanEval / MBPP / GSM8K | Planned | tier T1 below |
| 128K context | Planned | needs scaling plus a retrieval test |
| 250B model | Design only | `docs/`, needs a cluster |

## 6. Keywords

`code generation` · `code LLM` · `Qwen2.5-Coder` · `7B model` · `open weights` · `Apache-2.0` · `instruction tuning` · `LoRA` · `QLoRA` · `single-GPU inference` · `4-bit quantization` · `GGUF` · `agentic coding` · `small language model` · `efficient fine-tuning` · `reproducible evaluation` · `low-compute research` · `developer assistant` · `code completion` · `debugging` · `PyTorch` · `PEFT` · `Hugging Face`

## 7. Funding: what the money buys

Goal: turn the "planned" rows above into measured rows.

| Tier | Estimate | Output |
|---|---|---|
| T1 Evaluation | 20 GPU-hours, $25-40 | HumanEval, MBPP, GSM8K, ARC with logs |
| T2 QLoRA run | 120 GPU-hours, $150-250 | One adapter on 100M tokens, loss curve |
| T3 Instruction set | 400 GPU-hours, $600-900 | 100K clean, licensed, datasheeted samples |
| T4 Full fine-tune | 960 GPU-hours, $2,000-3,000 | ExaMind V2 weights, suite reproduced |

GPU-hours times published cloud list price ($1.20-3.00 per A100-hour, $2.00-3.50 per H100-hour). These are estimates with the arithmetic shown, not invoices. Each one becomes a measured figure in this table after the run.

A funder gets: a name in `SPONSORS.md`, the run logs with their grant ID, and a first look at the adapter and weights. Compute credits count as money.

## 8. Citation

```bibtex
@misc{examind2026,
  title  = {ExaMind: an open 7.6B code model you can run and fine-tune on one GPU},
  author = {AlphaExaAI},
  year   = {2026},
  url    = {https://huggingface.co/AlphaExaAI/ExaMind}
}
```

Contact: h.hleli@tuta.io · https://github.com/hleliofficiel/AlphaExaAI
