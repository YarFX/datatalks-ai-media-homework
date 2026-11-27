"""HW1: a ten-emotion sticker pack for one original llama mascot, made with Sana in one GPU Job.

One startup, one model load, ten generations. Runs inside the course's worker image
(docker.io/mnrozhkov/santa-worker:v0.1.0), which ships /app/common.py and /app/models.py,
so it reuses the course's Sana loader and pinned model revision.

Writes to --out:
  scene-01-<name>.png ... scene-10-<name>.png   the ten assets
  metrics.json                                   load time, per-asset latency, env
  assets.zip                                     everything above, for a one-click download

Local check without a GPU:  python mascot_worker.py --dry-run --out /tmp/hw1-dry
"""
from __future__ import annotations

import argparse
import json
import shutil
import statistics
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/app")  # the worker image keeps the course helpers here

# An original character: a dramatic, vain little llama. Not based on any existing cartoon.
CHARACTER = (
    "Lorenzo, a fluffy cream-white llama with a long neck, long curled eyelashes, "
    "a tiny tilted golden crown and a striped red-and-turquoise woven poncho; "
    "watercolor storybook illustration, soft painterly texture, "
    "sticker design, single character centered, plain white background, no text"
)

# One emotion per sticker: the character text stays the same, only the emotion changes.
SCENES = {
    "happy": "Lorenzo smiles widely with closed eyes, very happy.",
    "laughing": "Lorenzo laughs out loud, head thrown back, tears of joy.",
    "angry": "Lorenzo is furious, ears flat, stamping a hoof, cheeks puffed.",
    "shocked": "Lorenzo is shocked, eyes wide, jaw dropped, crown slipping off.",
    "crying": "Lorenzo cries dramatically, big tears streaming, hoof on forehead.",
    "in-love": "Lorenzo is in love, dreamy eyes, small red hearts floating around.",
    "thinking": "Lorenzo thinks hard, one hoof on chin, eyes looking up.",
    "sleepy": "Lorenzo is sleepy, yawning, eyes half closed.",
    "smug": "Lorenzo looks smug and proud, chin raised, eyes half closed, smirking.",
    "facepalm": "Lorenzo does a facepalm with one hoof, annoyed sigh.",
}

WIDTH = HEIGHT = 1024  # the checkpoint's native resolution
STEPS = 20
GUIDANCE = 4.5
SEED = 7  # one seed for every scene: only the scene text changes


def log(message: str) -> None:
    print(f"{datetime.now(timezone.utc).strftime('%H:%M:%S')} {message}", flush=True)


def env_info() -> dict:
    try:
        import diffusers
        import torch

        return {
            "gpu": torch.cuda.get_device_name(0),
            "cuda": torch.version.cuda,
            "torch": torch.__version__,
            "diffusers": diffusers.__version__,
            "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2),
        }
    except Exception as exc:  # dry run or missing packages
        return {"gpu": None, "note": repr(exc)}


class DryPipeline:
    """Stand-in for Sana so the file and metrics logic can be checked on a laptop."""

    def __call__(self, prompt, **_):
        from PIL import Image

        time.sleep(0.05)
        return type("Out", (), {"images": [Image.new("RGB", (WIDTH, HEIGHT), "teal")]})()


def load(dry: bool):
    if dry:
        return DryPipeline(), None
    from common import load_pipeline
    from models import SANA

    spec = SANA.with_overrides(width=WIDTH, height=HEIGHT, num_inference_steps=STEPS,
                               guidance_scale=GUIDANCE, seed=SEED)
    return load_pipeline(spec), spec


def generate(pipe, prompt: str, dry: bool):
    if dry:
        return pipe(prompt).images[0]
    import torch

    generator = torch.Generator(device="cuda").manual_seed(SEED)
    image = pipe(prompt=prompt, width=WIDTH, height=HEIGHT, num_inference_steps=STEPS,
                 guidance_scale=GUIDANCE, generator=generator).images[0]
    torch.cuda.synchronize()
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    # Copied into metrics.json: the worker can't see what the Job was created with.
    parser.add_argument("--region")
    parser.add_argument("--platform")
    parser.add_argument("--preset")
    parser.add_argument("--billing")
    args = parser.parse_args()

    started_at = datetime.now(timezone.utc).isoformat()
    t_run = time.perf_counter()
    args.out.mkdir(parents=True, exist_ok=True)
    # The bucket mount can't seek inside a file, so write locally, then copy each file over.
    staging = Path(tempfile.mkdtemp())

    log(f"{len(SCENES)} scenes, out: {args.out}")
    t = time.perf_counter()
    pipe, spec = load(args.dry_run)
    load_s = round(time.perf_counter() - t, 3)
    log(f"model loaded in {load_s:.1f} s")

    latency: dict[str, float] = {}
    files = []
    for i, (name, scene) in enumerate(SCENES.items(), 1):
        prompt = f"{CHARACTER}. {scene}"
        t = time.perf_counter()
        image = generate(pipe, prompt, args.dry_run)
        elapsed = round(time.perf_counter() - t, 3)  # generation only, not the PNG write
        latency[name] = elapsed
        file = f"scene-{i:02d}-{name}.png"
        image.save(staging / file)
        shutil.copyfile(staging / file, args.out / file)
        files.append(file)
        log(f"asset {i}/{len(SCENES)} {name} {elapsed:.2f} s")

    metrics = {
        "schema_version": 1,
        "mode": "job",
        "started_at": started_at,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "runtime_s": round(time.perf_counter() - t_run, 3),
        "load_s": load_s,
        "latency_s": latency,
        "median_s": round(statistics.median(latency.values()), 3),
        "first_asset_s": next(iter(latency.values())),
        "config": {
            "model": spec.model if spec else "dry-run",
            "model_revision": spec.model_revision if spec else None,
            "character": CHARACTER,
            "scenes": SCENES,
            "seed": SEED,
            "width": WIDTH,
            "height": HEIGHT,
            "num_inference_steps": STEPS,
            "guidance_scale": GUIDANCE,
        },
        "job": {"region": args.region, "platform": args.platform, "preset": args.preset,
                "billing": args.billing},
        "env": env_info(),
        "assets": files,
    }
    (staging / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    shutil.copyfile(staging / "metrics.json", args.out / "metrics.json")

    with zipfile.ZipFile(staging / "assets.zip", "w") as zf:
        for file in [*files, "metrics.json"]:
            zf.write(staging / file, file)
    shutil.copyfile(staging / "assets.zip", args.out / "assets.zip")
    log(f"median {metrics['median_s']:.2f} s per asset; finished: {args.out}")


if __name__ == "__main__":
    main()
