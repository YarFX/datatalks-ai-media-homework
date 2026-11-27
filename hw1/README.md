# Homework 1: GPU Media Worker

- Deadline: 2026-11-30 23:59 UTC
- Task: https://github.com/DataTalksClub/production-ai-agents-for-media-generation/blob/main/cohorts/2026/homework/01-consistent-media-generation-on-serverless-gpus/homework.md
- Submit: https://courses.datatalks.club/production-ai-agents-generative-media/homework/module1

## Idea

A ten-emotion sticker pack for **Lorenzo**, an original, slightly vain llama mascot: cream-white fur, a tiny tilted golden crown, a striped red-and-turquoise poncho, watercolor storybook style. The character text and seed stay fixed and only the emotion changes, so the run also tests how consistent one character stays across ten prompts.

![Ten Lorenzo stickers](results/sticker-pack-grid.jpg)

## How it ran

| | |
|---|---|
| Model | Sana 1600M 1024px (`Efficient-Large-Model/Sana_1600M_1024px_diffusers`, rev `ac0da2f`), 1024×1024, 20 steps, CFG 4.5, seed 7 |
| Modality | Image |
| Runner | One Nebius Serverless **Job**, course image `mnrozhkov/santa-worker:v0.1.0`, bucket mounted at `/data` |
| GPU | 1× NVIDIA H100 80GB (`gpu-h100-sxm`, `1gpu-16vcpu-200gb`), eu-north1, **preemptible** |
| Price | $0.79 per GPU-hour, spot snapshot 2026-11-27 (effective 09:01 UTC) |
| Date | 2026-11-27, Job created 12:13:36 UTC, finished 12:18:16 UTC |

Files: [mascot_worker.py](mascot_worker.py) (the worker), [compute_cost.py](compute_cost.py) (the cost split), [results/](results/) (the ten PNGs, `metrics.json`, `cost.json`).

## Times

| Part | Seconds | Paid |
|---|---:|---|
| Startup: Job `created_at` → `started_at` (VM + image pull) | 173.9 | once per run |
| Model load: Sana download (~10 GB) + load to GPU | 91.6 | once per run |
| First asset (warm-up) | 6.10 | — |
| **Median per asset** (10 assets) | **0.647** | per asset |

Peak VRAM 10.9 GB. Whole Job, create to finish: 280.5 s.

## Cost (lesson 05 method)

`F = price/s × (startup + load)`, `c = price/s × median`, cost per asset at N = `F/N + c`

| | USD |
|---|---:|
| Fixed cost per run F | 0.0583 |
| Marginal cost per asset c | 0.000142 |
| Per asset at N = 1 | 0.0584 |
| Per asset at N = 10 | 0.0060 |
| Per asset at N = 100 | 0.00072 |
| **Per asset at N = 1000** | **0.00020** |
| This run, create → finish (280.5 s) | ≈ 0.062 |

Left out: container disk, the first-asset warm-up, retries. Spot prices change every 15 minutes, so this is a projection at the snapshot price, not the billed amount.

## What I noticed

- **Fixed cost dominates.** 265 s of startup and loading against 0.65 s per sticker: ten stickers cost almost the same as one. Batching (Module 3) and caching the weights are where the money is.
- **Consistency is decent for identity, weak for poses.** Crown, poncho and fur color hold in all ten. Facial emotions mostly land (happy, laughing, shocked, in love, sleepy, smug). Gestures don't: no hoof on the chin for "thinking", no facepalm, and "crying" is barely sad. A prompt and a seed describe a character; they don't pin its pose.
