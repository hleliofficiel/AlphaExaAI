"""Entry point for training.

This file used to print random numbers and call it a loss. It now runs a real
training loop.

- CPU, finishes in seconds, proves the pipeline works:  python src/train.py
- Real fine-tuning of a 7B model on your data (needs a GPU):
      python src/finetune_lora.py --data data/samples.jsonl --qlora
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from train_tiny import main  # noqa: E402

if __name__ == "__main__":
    main()
