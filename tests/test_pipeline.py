"""Real tests: they train a model and check that the loss goes down.

Run: python -m pytest tests/test_pipeline.py -v
"""

import json
import os
import subprocess
import sys

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from train_tiny import TinyGPT  # noqa: E402


def test_forward_shapes():
    model = TinyGPT(vocab=20, n_embd=32, n_head=2, n_layer=1, block=16)
    x = torch.randint(0, 20, (3, 16))
    y = torch.randint(0, 20, (3, 16))
    logits, loss = model(x, y)
    assert logits.shape == (3, 16, 20)
    assert loss.item() > 0


def test_causal_mask_blocks_future():
    """Changing a later token must not change the earlier predictions."""
    torch.manual_seed(0)
    model = TinyGPT(vocab=20, n_embd=32, n_head=2, n_layer=1, block=16).eval()
    x = torch.randint(0, 20, (1, 10))
    x2 = x.clone()
    x2[0, -1] = (x2[0, -1] + 1) % 20
    with torch.no_grad():
        a, _ = model(x)
        b, _ = model(x2)
    assert torch.allclose(a[0, :-1], b[0, :-1], atol=1e-5)


def test_training_reduces_loss(tmp_path):
    """Train for a few steps and require the loss to fall."""
    out = tmp_path / "tiny"
    cmd = [sys.executable, os.path.join(ROOT, "src", "train_tiny.py"),
           "--steps", "120", "--out", str(out)]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    assert res.returncode == 0, res.stderr

    metrics = json.loads((out / "metrics.json").read_text())
    assert metrics["loss_last"] < metrics["loss_first"] * 0.7, metrics
    assert (out / "tiny.pt").exists()


def test_lora_script_compiles():
    path = os.path.join(ROOT, "src", "finetune_lora.py")
    source = open(path).read()
    compile(source, path, "exec")
