# **AlphaExaAI — Open Model Project**

_An open-source project that builds and studies small and mid-size language models, with real code, real numbers, and clear limits._

<p align="center">

![Status](https://img.shields.io/badge/Status-ExaMind_V2_V1--beta-yellow?style=for-the-badge&logo=statuspage)
![Model](https://img.shields.io/badge/Model-7.6B_Qwen2_fine--tune-blue?style=for-the-badge&logo=brain)
![HuggingFace](https://img.shields.io/badge/🤗_HuggingFace-Available_Now-yellow?style=for-the-badge)
![License](https://img.shields.io/badge/License-Apache_2.0-orange?style=for-the-badge&logo=apache)
![GPU](https://img.shields.io/badge/Inference-Needs_a_GPU-lightgrey?style=for-the-badge&logo=nvidia)

</p>

---

## ⚠️ Project status: what is real and what is not

This section exists because earlier versions of this README claimed more than the code could support. Read it before you use anything here.

| Item | Status |
|---|---|
| **ExaMind model weights** (7.6B, Qwen2.5-Coder-7B fine-tune) | **Real.** Hosted on Hugging Face. 30.5 GB in safetensors. Needs a GPU, or about 16 GB of RAM with 4-bit quantization. |
| **Training code in this repo** | **Real, and now tested.** `src/train.py` and `src/train_tiny.py` train a small model on a CPU in seconds. `src/finetune_lora.py` does LoRA/QLoRA fine-tuning of a 7B model on a GPU. |
| **Benchmark table below** | **Not verified.** The numbers were never reproduced in this repository. No command or log here produced them. Treat them as claims, not results. |
| **"AlphaExaAI 250B"** | **A design proposal only.** No weights, no training runs, no code path that builds it. See `docs/Training_Plan_Exascale.md`. |
| **ExaMind-Dataset (569K samples)** | **Not published in this repo.** No dataset file is present. |
| **128K context window** | **Not tested here.** The base model supports 32K natively; long context needs RoPE scaling and an actual long-document test. |
| **"92% prompt injection resistance"** | **Not measured.** No evaluation script or result file exists. |

We wrote the table above so that a reader can check every line. If a claim has no command behind it, it does not belong in this README.

---

## 🚀 What is ExaMind?

**ExaMind** is a fine-tune of **Qwen2.5-Coder-7B** (7.62B parameters), published on Hugging Face. It is a chat and code model. It is not trained from scratch by this repository.

- 🖥️ Code generation and debugging
- 🧩 Multi-step reasoning
- 🌍 Multilingual (inherited from the base model)
- ⚙️ Runs on one GPU with 4-bit quantization, or on CPU with enough RAM

### Quick Start

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

name = "AlphaExaAI/ExaMind"
tokenizer = AutoTokenizer.from_pretrained(name)

# 4-bit keeps the model near 5 GB of VRAM. Remove this block if you have 32 GB+ of RAM.
quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
model = AutoModelForCausalLM.from_pretrained(name, quantization_config=quant, device_map="auto")

messages = [{"role": "user", "content": "Explain how to secure a REST API."}]
inputs = tokenizer.apply_chat_template(messages, return_tensors="pt", add_generation_prompt=True).to(model.device)
outputs = model.generate(inputs, max_new_tokens=256, temperature=0.7, do_sample=True,
                         pad_token_id=tokenizer.eos_token_id)
print(tokenizer.decode(outputs[0][inputs.shape[-1]:], skip_special_tokens=True))
```

The model card is here: https://huggingface.co/AlphaExaAI/ExaMind

---

## 🧪 Train it yourself

```bash
pip install -r requirements-cpu.txt      # torch + pytest, CPU only
python src/train.py --steps 300           # real training, about 10 s on 2 CPU cores
python -m pytest tests/test_pipeline.py -v
```

What you should see (measured on 2 CPU cores, Ubuntu 24.04):

```
corpus chars=431 vocab=34 params=235,042
loss first 10 steps: 2.809 -> last 10 steps: 0.102
trained 300 steps in 8.7s on CPU
```

The model is tiny on purpose. It shows that the loop is real: the loss comes from data, and it falls. A model this small learns to imitate the sample text and nothing more.

### Fine-tune ExaMind on your own data (GPU)

Your data is JSONL, one record per line:

```json
{"instruction": "What does a 404 status code mean?", "response": "404 means ..."}
```

```bash
pip install -r requirements.txt
python src/finetune_lora.py --data data/samples.jsonl --qlora --out out/adapter
python src/infer.py --adapter out/adapter --qlora --prompt "What is a 404?"
```

A 24 GB GPU (RTX 4090, A10) is enough for QLoRA with the defaults. Report the loss you see. Do not copy numbers from another project.

---

## 📊 Benchmark claims (not verified)

The numbers below came with the model release. **They are not reproduced by any script in this repository.** If you re-run a benchmark, replace the value with your own and add the command and the log to `results/`.

| Benchmark | Claimed score | Reproduced here? |
|-----------|---------------|------------------|
| MMLU – World Religions (0-shot) | 94.8% | No |
| MMLU – Overall (5-shot) | 72.1% | No |
| HumanEval pass@1 | 79.3% | No |
| MBPP pass@1 | 71.8% | No |
| GSM8K (8-shot CoT) | 82.4% | No |
| ARC-Challenge (25-shot) | 68.4% | No |
| HellaSwag (10-shot) | 78.9% | No |

A benchmark number without a command, a seed and a log is not a result. Add all three, or remove the row.

---

## 🌌 What this project is working on

1. **Agentic use.** Tool calling and multi-step code tasks, with the base model plus prompts, not a new architecture.
2. **Efficient training.** LoRA and QLoRA so one GPU can adapt the model. No exascale claims.
3. **Long context.** Test before claiming: any context length above 32K needs a measured retrieval test.
4. **A real dataset release.** The 569K-sample dataset is not in this repo yet. Publishing it is real work: cleaning, licensing, and a datasheet.

### Roadmap

- [x] **ExaMind** — published on Hugging Face
- [x] **Working training and test code** — in this repo
- [ ] **ExaMind-GGUF** — quantized builds for CPU and small GPUs
- [ ] **ExaMind-Dataset** — cleaned and published with a datasheet
- [ ] **Reproduced benchmarks** — every number with a script and a log
- [ ] **AlphaExaAI 250B** — a design proposal in `docs/`, not a model. It needs a cluster and millions of dollars of compute. Do not expect weights.

---

## 🤝 We welcome contributors

AlphaExaAI is community-driven. The most useful contributions right now:

| Who | How you can help |
|-----|------------------|
| 🧑‍💻 **Developers** | Real training code, bug fixes, quantization scripts |
| 🔬 **Research teams** | Reproduce a benchmark and publish the log |
| 🏫 **Universities** | Student projects, evaluation, honest reviews |
| 🏢 **Organizations** | GPU credits for reproducible evaluation |
| 🌍 **Community** | Documentation, translations, bug reports |

### How to contribute

1. **Fork** this repository
2. **Create** a branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md).

**House rule:** every claim in a pull request needs a command that produces it.

---

## 🏫 Universities and research teams

If you want to use ExaMind in research, contribute compute, or co-author work, [open a collaboration issue](https://github.com/hleliofficiel/AlphaExaAI/issues/new?template=collaboration.yml) or write to **h.hleli@tuta.io**.

---

## 💖 Support AlphaExaAI

| Platform | Link |
|----------|------|
| **GitHub Sponsors** | [Sponsor @hleliofficiel](https://github.com/sponsors/hleliofficiel) |

### 🖥️ Resource contributions

GPU cloud credits, HPC time and storage all help. They pay for one thing: reproducible evaluation.

---

## 🏆 Thanks

| Contributor | Role |
|-------------|------|
| **[@hleliofficiel](https://github.com/hleliofficiel)** | Lead researcher and founder |
| **Qwen Team** | Base model and architecture |
| **[@HuggingFace](https://huggingface.co)** | Model hosting |
| **AlphaExaAI community** | Testing, feedback, bug reports |

---

## 🔗 Links

| Resource | URL |
|----------|-----|
| 🤗 **Model** | [AlphaExaAI/ExaMind](https://huggingface.co/AlphaExaAI/ExaMind) |
| 🤗 **Organization** | [huggingface.co/AlphaExaAI](https://huggingface.co/AlphaExaAI) |
| 💻 **GitHub** | [github.com/hleliofficiel/AlphaExaAI](https://github.com/hleliofficiel/AlphaExaAI) |
| 📧 **Email** | h.hleli@tuta.io |

---

## 📜 License

**Apache License 2.0** — free for commercial use, modification and distribution. The base model was released under the same license, so the terms carry over.

See [LICENSE](LICENSE) for the full text.

---

<p align="center">

**Built by the AlphaExaAI team — 2026**

*Show the number, or do not make the claim.*

</p>
