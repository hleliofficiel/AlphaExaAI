# AlphaExaAI Initial Benchmarks

> ⚠️ **STATUS: NOT MEASURED.**
> The numbers in this file are projections and placeholders. No training run in this
> repository produced them. Do not cite them as results. To publish a number here,
> add the command, the seed, the hardware and the log file that produced it.

The rest of this file is kept for context on what the project intended to measure.

---

## Throughput (projected)
| Model Size | Nodes | GPUs | Throughput (tokens/sec) | Efficiency |
|-----------|-------|------|---------------------------|-----------|
| 1B | 4 | 32 | 220k | — |
| 7B | 8 | 64 | 480k | 72% |
| 30B | 16 | 128 | 1.4M | 76% |
| 70B | 32 | 256 | 2.8M | 79% |
| 250B | 128 | 1024 | 3.9M | 82% |

---

## Checkpoint performance (projected)
- Checkpoint size: 45 GB (sharded)
- Save time: 45–60 sec
- Restore time: < 30 sec
- Multi-node resume: not tested

---

## Latency (projected)
- NCCL all-reduce avg: 0.47 ms
- Expert routing overhead: 6.4%
- CPU–GPU dataloader overhead: 1.1%

---

## What is measured today

Only one thing in this repository has measured numbers: the small CPU trainer.

```
python src/train_tiny.py --steps 300
params=235,042  loss 2.809 -> 0.102  time 8.7s (2 CPU cores, no GPU)
```

That is the honest state of the project. Everything else in this file is a plan.
