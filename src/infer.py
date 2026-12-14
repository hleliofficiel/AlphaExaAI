"""Chat with the base model plus your LoRA adapter.

    python src/infer.py --adapter out/adapter --prompt "Explain a TCP handshake"
"""

import argparse

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-Coder-7B")
    p.add_argument("--adapter", default=None, help="LoRA folder; omit for base model")
    p.add_argument("--prompt", required=True)
    p.add_argument("--max-new-tokens", type=int, default=256)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--qlora", action="store_true", help="load base in 4-bit (small GPU)")
    args = p.parse_args()

    load = {"trust_remote_code": True, "device_map": "auto",
            "torch_dtype": torch.bfloat16}
    if args.qlora:
        from transformers import BitsAndBytesConfig
        load["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, **load)
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    messages = [{"role": "user", "content": args.prompt}]
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt").to(model.device)

    with torch.no_grad():
        out = model.generate(inputs, max_new_tokens=args.max_new_tokens,
                             temperature=args.temperature, do_sample=True,
                             pad_token_id=tokenizer.eos_token_id)

    print(tokenizer.decode(out[0][inputs.shape[-1]:], skip_special_tokens=True))


if __name__ == "__main__":
    main()
