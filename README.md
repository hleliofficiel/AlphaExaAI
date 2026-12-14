# **AlphaExaAI — Open Model Project**

_ExaMind is an open 7.6B code model you can run and fine-tune on one 24 GB GPU._

**For students, startups and labs without a cluster.** Every number here comes with the command that made it. Model card, keywords and funding plan: [MODEL_CARD.md](MODEL_CARD.md).

![Model](https://img.shields.io/badge/Model-7.6B_Qwen2.5--Coder-blue?style=for-the-badge)
![License](https://img.shields.io/badge/License-Apache_2.0-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-v1--beta-yellow?style=for-the-badge)

---

## ✅ Evidence status

| Item | Status |
|---|---|
| ExaMind weights (7.6B, Qwen2.5-Coder-7B fine-tune) | **Released.** 30.5 GB safetensors on Hugging Face. Runs on one 24 GB GPU. |
| Training code | **Tested.** `src/train_tiny.py` trains on a CPU in 10 s. `src/finetune_lora.py` does QLoRA on a 7B model. |
| Benchmark table below | **Reported by the release, not yet reproduced here.** Reproduction is tier T1 in the funding plan. |
| "AlphaExaAI 250B" | **Design proposal.** No weights. See `docs/`. |
| ExaMind-Dataset (569K) | **Not published.** No file in this repo. |
| 128K context | **Not tested.** Base is 32K; longer needs RoPE scaling and a test. |
| 92% prompt-injection resistance | **Not measured.** No script, no result file. |

We print this table because a reader who runs `src/train_tiny.py` and watches the loss fall will trust the rest.

---

## 🚀 What is ExaMind?

A fine-tune of **Qwen2.5-Coder-7B** (7.62B parameters), published on Hugging Face. A chat and code model. Not trained from scratch here.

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

Tiny on purpose: it proves the loop is real. This model imitates the sample text and nothing more.

**Fine-tune ExaMind on your data (24 GB GPU):**

```bash
pip install -r requirements.txt
python src/finetune_lora.py --data data/samples.jsonl --qlora --out out/adapter
python src/infer.py --adapter out/adapter --qlora --prompt "What is a 404?"
```

---

## 📊 Benchmarks: reported, pending reproduction

Reported scores from the model release. The evidence column stays empty until we run it. Reproduction costs about 20 GPU-hours ($25-40) — tier T1 in [MODEL_CARD.md](MODEL_CARD.md).

| Benchmark | Reported | Reproduced |
|---|---|---|
| MMLU Overall (5-shot) | 72.1% | No |
| HumanEval pass@1 | 79.3% | No |
| MBPP pass@1 | 71.8% | No |
| GSM8K (8-shot CoT) | 82.4% | No |
| ARC-Challenge (25-shot) | 68.4% | No |
| HellaSwag (10-shot) | 78.9% | No |

Rule: a number ships with a command, a seed and a log. Then it moves into `results/`.

---

## 🌌 Roadmap

- [x] ExaMind on Hugging Face
- [x] Working training and test code
- [ ] ExaMind-GGUF — CPU and small-GPU builds
- [ ] ExaMind-Dataset — cleaned, licensed, datasheeted
- [ ] Reproduced benchmarks — every number with a log
- [ ] AlphaExaAI 250B — design proposal only, needs a cluster

---

## 🤝 Help, and support

| Who | How |
|---|---|
| Developers | Training code, bug fixes, quantization |
| Research teams | Reproduce a benchmark, publish the log |
| Universities | Evaluation, student projects, review |
| Organizations | GPU credits for reproducible evaluation |

**Support:** [GitHub Sponsors](https://github.com/sponsors/hleliofficiel) · GPU credits and HPC time also help. They pay for one thing: a number nobody has to take on faith.

Collaboration: [open an issue](https://github.com/hleliofficiel/AlphaExaAI/issues) or write to h.hleli@tuta.io.

---

## 🔍 Keywords

`code generation` · `code LLM` · `Qwen2.5-Coder` · `7B model` · `open weights` · `Apache-2.0` · `instruction tuning` · `LoRA` · `QLoRA` · `single-GPU inference` · `4-bit quantization` · `GGUF` · `agentic coding` · `small language model` · `efficient fine-tuning` · `reproducible evaluation` · `low-compute research` · `developer assistant` · `debugging` · `PyTorch` · `PEFT`

---

## 🔗 Links

| Resource | URL |
|---|---|
| Model | [AlphaExaAI/ExaMind](https://huggingface.co/AlphaExaAI/ExaMind) |
| Model card | [MODEL_CARD.md](MODEL_CARD.md) — description, keywords, funding |
| Organization | [huggingface.co/AlphaExaAI](https://huggingface.co/AlphaExaAI) |
| Email | h.hleli@tuta.io |

---

**License:** Apache-2.0 — commercial use, modification and distribution allowed.

<p align="center"><em>The smallest open code model project that shows you every number.</em></p>
