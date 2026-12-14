"""Small, real training run that finishes on a CPU in under a minute.

Purpose: prove the training loop is real. The loss is computed from data,
not generated at random. The model is small, so the text it learns to write
is simple - that is expected.

    python src/train_tiny.py --steps 300
"""

import argparse
import json
import os
import time

import torch
import torch.nn as nn
import torch.nn.functional as F

TEXT = """
AlphaExaAI is an open source project. It trains small language models.
A model learns from text. The model reads a token and predicts the next token.
Training repeats this many times. Each round the loss should go down.
If the loss does not go down, the data or the learning rate is wrong.
Write code. Test code. Measure the result. Report the real number.
An honest project shows its numbers. An honest project shows its limits.
"""


class Block(nn.Module):
    def __init__(self, n_embd, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(n_embd)
        self.attn = nn.MultiheadAttention(n_embd, n_head, batch_first=True)
        self.ln2 = nn.LayerNorm(n_embd)
        self.mlp = nn.Sequential(nn.Linear(n_embd, 4 * n_embd), nn.GELU(),
                                 nn.Linear(4 * n_embd, n_embd))

    def forward(self, x, mask):
        h = self.ln1(x)
        a, _ = self.attn(h, h, h, attn_mask=mask, need_weights=False)
        x = x + a
        return x + self.mlp(self.ln2(x))


class TinyGPT(nn.Module):
    def __init__(self, vocab, n_embd=96, n_head=4, n_layer=2, block=64):
        super().__init__()
        self.block = block
        self.tok = nn.Embedding(vocab, n_embd)
        self.pos = nn.Embedding(block, n_embd)
        self.blocks = nn.ModuleList([Block(n_embd, n_head) for _ in range(n_layer)])
        self.ln = nn.LayerNorm(n_embd)
        self.head = nn.Linear(n_embd, vocab)
        mask = torch.triu(torch.full((block, block), float("-inf")), diagonal=1)
        self.register_buffer("mask", mask, persistent=False)

    def forward(self, idx, targets=None):
        B, T = idx.shape
        x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
        for blk in self.blocks:
            x = blk(x, self.mask[:T, :T])
        logits = self.head(self.ln(x))
        if targets is None:
            return logits, None
        return logits, F.cross_entropy(logits.view(-1, logits.size(-1)),
                                       targets.reshape(-1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, default=300)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--lr", type=float, default=3e-3)
    p.add_argument("--out", default="out/tiny")
    args = p.parse_args()

    torch.manual_seed(0)
    chars = sorted(set(TEXT))
    stoi = {c: i for i, c in enumerate(chars)}
    itos = {i: c for c, i in stoi.items()}
    data = torch.tensor([stoi[c] for c in TEXT])

    block = 48
    model = TinyGPT(len(chars), block=block)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)
    n_params = sum(p_.numel() for p_ in model.parameters())
    print(f"corpus chars={len(TEXT)} vocab={len(chars)} params={n_params:,}")

    def batch():
        ix = torch.randint(len(data) - block - 1, (args.batch,))
        x = torch.stack([data[i:i + block] for i in ix])
        y = torch.stack([data[i + 1:i + block + 1] for i in ix])
        return x, y

    t0 = time.time()
    losses = []
    for step in range(1, args.steps + 1):
        x, y = batch()
        _, loss = model(x, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
        if step % 50 == 0 or step == 1:
            print(f"step {step:4d} loss {loss.item():.4f}")

    first = sum(losses[:10]) / 10
    last = sum(losses[-10:]) / 10
    elapsed = time.time() - t0
    print(f"loss first 10 steps: {first:.3f} -> last 10 steps: {last:.3f}")
    print(f"trained {args.steps} steps in {elapsed:.1f}s on CPU")

    os.makedirs(args.out, exist_ok=True)
    torch.save({"state": model.state_dict(), "chars": chars, "block": block},
               f"{args.out}/tiny.pt")

    model.eval()
    idx = torch.tensor([[stoi["A"]]])
    with torch.no_grad():
        for _ in range(120):
            logits, _ = model(idx[:, -block:])
            probs = F.softmax(logits[0, -1] / 0.8, dim=-1)
            idx = torch.cat([idx, torch.multinomial(probs, 1).view(1, 1)], dim=1)
    sample = "".join(itos[i] for i in idx[0].tolist())
    print("--- generated sample ---")
    print(sample.replace("\n", " "))

    with open(f"{args.out}/metrics.json", "w") as f:
        json.dump({"params": n_params, "steps": args.steps,
                   "loss_first": round(first, 4), "loss_last": round(last, 4),
                   "seconds": round(elapsed, 1), "sample": sample}, f, indent=2)
    print(f"saved checkpoint and metrics to {args.out}")


if __name__ == "__main__":
    main()
