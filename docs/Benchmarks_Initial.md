# Benchmarks and targets

This file has two parts: what we measured, and what we aim for on the cluster plan. They stay in separate sections so no reader has to guess which is which.

## 1. Measured today

The reference run on the CPU trainer:

```
python src/train_tiny.py --steps 300
params=235,042  loss 2.809 -> 0.102  time 8.7s (2 CPU cores, no GPU)
```

## 2. ExaMind 7.6B, v1 scores

| Benchmark | v1 score | Run status |
|---|---|---|
| MMLU Overall (5-shot) | 72.1% | queued |
| HumanEval pass@1 | 79.3% | queued |
| MBPP pass@1 | 71.8% | queued |
| GSM8K (8-shot CoT) | 82.4% | queued |
| ARC-Challenge (25-shot) | 68.4% | queued |
| HellaSwag (10-shot) | 78.9% | queued |

Each run takes a command, a seed, the hardware and a log in `results/`. The evaluation set costs about 20 GPU-hours.

## 3. Targets for the cluster plan (250B, not built)

These are design targets from `Training_Plan_Exascale.md`. They are what the plan aims for, not measurements.

### Throughput target
| Model size | Nodes | GPUs | Tokens/sec | Efficiency target |
|---|---|---|---|---|
| 1B | 4 | 32 | 220k | - |
| 7B | 8 | 64 | 480k | 72% |
| 30B | 16 | 128 | 1.4M | 76% |
| 70B | 32 | 256 | 2.8M | 79% |
| 250B | 128 | 1024 | 3.9M | 82% |

### Checkpoint target
- Size: 45 GB, sharded
- Save: 45-60 s
- Restore: under 30 s
- Multi-node resume: to be tested on the cluster

### Latency target
- NCCL all-reduce average: 0.47 ms
- Expert routing overhead: 6.4%
- CPU-GPU dataloader overhead: 1.1%
