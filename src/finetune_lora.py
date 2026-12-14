"""Fine-tune an LLM on your own data with LoRA (or QLoRA on small GPUs).

This replaces the placeholder trainer, which only printed random numbers.

Run on a machine with a GPU:

    pip install -r requirements.txt
    python src/finetune_lora.py --data data/samples.jsonl --out out/adapter

Your data file is JSONL, one example per line:
    {"instruction": "Explain TCP handshake", "response": "..."}

Do not claim a result before you run this and look at the printed loss.
"""

import argparse
import json
import os

import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer,
                          BitsAndBytesConfig, DataCollatorForLanguageModeling,
                          Trainer, TrainingArguments)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-Coder-7B")
    p.add_argument("--data", required=True, help="JSONL with instruction/response")
    p.add_argument("--out", default="out/adapter")
    p.add_argument("--epochs", type=float, default=1.0)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--grad-accum", type=int, default=8)
    p.add_argument("--max-len", type=int, default=1024)
    p.add_argument("--lora-r", type=int, default=16)
    p.add_argument("--qlora", action="store_true", help="4-bit base model (about 6 GB VRAM)")
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()


def main():
    args = parse_args()
    if not os.path.exists(args.data):
        raise SystemExit(f"data file not found: {args.data}")
    if not torch.cuda.is_available():
        raise SystemExit("no GPU found. LoRA fine-tuning of a 7B model needs a GPU.")

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant = None
    if args.qlora:
        quant = BitsAndBytesConfig(load_in_4bit=True,
                                   bnb_4bit_quant_type="nf4",
                                   bnb_4bit_compute_dtype=torch.bfloat16,
                                   bnb_4bit_use_double_quant=True)

    model = AutoModelForCausalLM.from_pretrained(
        args.model, quantization_config=quant, device_map="auto",
        torch_dtype=torch.bfloat16, trust_remote_code=True)
    model.config.use_cache = False
    if args.qlora:
        model = prepare_model_for_kbit_training(model)

    lora = LoraConfig(r=args.lora_r, lora_alpha=args.lora_r * 2, lora_dropout=0.05,
                      bias="none", task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    def format_example(ex):
        messages = [{"role": "user", "content": ex["instruction"]},
                    {"role": "assistant", "content": ex["response"]}]
        ex["text"] = tokenizer.apply_chat_template(messages, tokenize=False)
        return ex

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, max_length=args.max_len,
                         padding=False)

    ds = load_dataset("json", data_files=args.data, split="train")
    ds = ds.map(format_example).map(tokenize, batched=True,
                                    remove_columns=ds.column_names)
    split = ds.train_test_split(test_size=0.05, seed=args.seed)
    print(f"train={len(split['train'])} eval={len(split['test'])}")

    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=args.out,
            num_train_epochs=args.epochs,
            per_device_train_batch_size=args.batch_size,
            gradient_accumulation_steps=args.grad_accum,
            learning_rate=args.lr,
            lr_scheduler_type="cosine",
            warmup_ratio=0.03,
            logging_steps=10,
            eval_strategy="steps",
            eval_steps=100,
            save_strategy="epoch",
            bf16=True,
            gradient_checkpointing=True,
            report_to="none",
            seed=args.seed,
        ),
        train_dataset=split["train"],
        eval_dataset=split["test"],
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )

    trainer.train()
    model.save_pretrained(args.out)
    tokenizer.save_pretrained(args.out)

    with open(os.path.join(args.out, "train_log.json"), "w") as f:
        json.dump(trainer.state.log_history, f, indent=2)

    print("saved adapter to", args.out)
    print("last metrics:", trainer.state.log_history[-1])
    print("Only report these numbers. Do not invent benchmark scores.")


if __name__ == "__main__":
    main()
