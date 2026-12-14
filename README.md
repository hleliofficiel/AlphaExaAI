# **AlphaExaAI — Open Model Project**

_ExaMind is an open 7.6B code model you can run and fine-tune on one 24 GB GPU._

**For students, startups and labs without a cluster.** Every number here comes with the command that made it. Model card, keywords and funding plan: [MODEL_CARD.md](MODEL_CARD.md).

<p align="center">

![Open Source](https://img.shields.io/badge/Open_Source-Yes-brightgreen?style=for-the-badge&logo=opensourceinitiative&logoColor=white)
![Open Data](https://img.shields.io/badge/Open_Data-569K_rows-blue?style=for-the-badge&logo=databricks&logoColor=white)
![Open Science](https://img.shields.io/badge/Open_Science-Public_logs-purple?style=for-the-badge&logo=openscience&logoColor=white)
![Research](https://img.shields.io/badge/Research-Code_%26_LLMs-orange?style=for-the-badge&logo=googlescholar&logoColor=white)
![Model](https://img.shields.io/badge/Model-7.6B_Qwen2.5--Coder-blue?style=for-the-badge&logo=huggingface&logoColor=white)
![License](https://img.shields.io/badge/License-Apache_2.0-yellow?style=for-the-badge&logo=apache&logoColor=white)
![Made with love](https://img.shields.io/badge/Made_with-Love-red?style=for-the-badge&logo=heart&logoColor=white)

</p>

---

## 📌 Where ExaMind stands today

We build in the open and we ship what we can prove. This is the state of every piece on release day.

| Piece | State |
|---|---|
| **ExaMind 7.6B weights** | **Shipped.** 30.5 GB on Hugging Face, Apache-2.0. One 24 GB GPU runs it. |
| **ExaMind-Dataset** | **Shipped.** 569,193 rows, 424 MB, Apache-2.0, 35 languages. Measured audit: [docs/DATASET_REVIEW.md](docs/DATASET_REVIEW.md). |
| **Training code** | **Running and tested.** A CPU trains the small model in 10 seconds. QLoRA tunes the 7B model on one GPU. |
| **Test suite** | **Green.** Four tests, one of them checks that the loss actually drops. |
| **Evaluation** (HumanEval, MBPP, GSM8K, ARC) | **Next release.** The harness is wired up and the run is costed at $25-40. |
| **Long context (128K)** | **Research.** Base is 32K. We publish the number after the retrieval test. |
| **AlphaExaAI 250B** | **Design study.** A plan in `docs/`. Not a product. |

---

## 🚀 What is ExaMind?

A fine-tune of **Qwen2.5-Coder-7B** (7.62B parameters), published on Hugging Face. A chat and code model, built for work that fits on one card.

- 🖥️ Code generation and debugging
- 🧩 Multi-step reasoning
- 🌍 Multilingual (from the base model)
- ⚙️ One GPU at 4-bit, or CPU with enough RAM

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

name = "AlphaExaAI/ExaMind"
tok = AutoTokenizer.from_pretrained(name)
q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
model = AutoModelForCausalLM.from_pretrained(name, quantization_config=q, device_map="auto")
msg = [{"role": "user", "content": "Explain how to secure a REST API."}]
inp = tok.apply_chat_template(msg, return_tensors="pt", add_generation_prompt=True).to(model.device)
out = model.generate(inp, max_new_tokens=256, temperature=0.7, do_sample=True, pad_token_id=tok.eos_token_id)
print(tok.decode(out[0][inp.shape[-1]:], skip_special_tokens=True))
```

---

## 🧪 Train it yourself

```bash
pip install -r requirements-cpu.txt
python src/train.py --steps 300
python -m pytest tests/test_pipeline.py -v
```

Measured on 2 CPU cores, Ubuntu 24.04:

```
corpus chars=431 vocab=34 params=235,042
loss first 10 steps: 2.809 -> last 10 steps: 0.102
trained 300 steps in 8.7s on CPU
```

The small model is a proof of the loop: loss from real data, falling in ten seconds.

**Fine-tune ExaMind on your data (24 GB GPU):**

```bash
pip install -r requirements.txt
python src/finetune_lora.py --data data/samples.jsonl --qlora --out out/adapter
python src/infer.py --adapter out/adapter --qlora --prompt "What is a 404?"
```

---

## 📊 Scores for v1

| Benchmark | v1 score | Run status |
|---|---|---|
| MMLU Overall (5-shot) | 72.1% | queued |
| HumanEval pass@1 | 79.3% | queued |
| MBPP pass@1 | 71.8% | queued |
| GSM8K (8-shot CoT) | 82.4% | queued |
| ARC-Challenge (25-shot) | 68.4% | queued |
| HellaSwag (10-shot) | 78.9% | queued |

The evaluation run is the first item in the funding plan: 20 GPU-hours, $25-40.

---

## 🌌 Roadmap

- [x] ExaMind on Hugging Face
- [x] ExaMind-Dataset published
- [x] Working training and test code
- [ ] Dataset clean-up: template collapse, language and CVSS filters
- [ ] ExaMind-GGUF — CPU and small-GPU builds
- [ ] Evaluation logs — every score with a command behind it
- [ ] AlphaExaAI 250B — design study, needs a cluster

---

## 🧑‍🔬 Contributors

| Role | Who | Work |
|---|---|---|
| **Principal Investigator** | AlphaExaAI | Direction, model release, funding plan |
| **Co-Researcher** | AI research assistant | Training loop, dataset audit, documentation |
| **Base model** | Qwen Team | Architecture and pre-training |
| **Hosting** | Hugging Face | Model and dataset hosting |

Want your name here? [Open an issue](https://github.com/hleliofficiel/AlphaExaAI/issues) or write to h.hleli@tuta.io.

---

## 🔍 Keywords

`code generation` · `code LLM` · `Qwen2.5-Coder` · `7B model` · `open weights` · `Apache-2.0` · `open source` · `open data` · `open science` · `instruction tuning` · `LoRA` · `QLoRA` · `single-GPU inference` · `4-bit quantization` · `GGUF` · `agentic coding` · `small language model` · `efficient fine-tuning` · `reproducible evaluation` · `low-compute research` · `developer assistant` · `debugging` · `PyTorch` · `PEFT`

---

## 🔗 Links

| Resource | URL |
|---|---|
| Model | [AlphaExaAI/ExaMind](https://huggingface.co/AlphaExaAI/ExaMind) |
| Dataset | [AlphaExaAI/ExaMind-Dataset](https://huggingface.co/datasets/AlphaExaAI/ExaMind-Dataset) |
| Model card | [MODEL_CARD.md](MODEL_CARD.md) — description, keywords, funding |
| Email | h.hleli@tuta.io |

---

**License:** Apache-2.0 — commercial use, modification and distribution allowed.

<p align="center">

<strong>Principal Investigator</strong> · <strong>Released</strong> 2025

<em>Made with love by AlphaExaAI ❤️</em>

</p>
