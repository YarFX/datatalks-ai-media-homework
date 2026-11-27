# HW1 runbook: Lorenzo the llama sticker pack on a spot H100 (Job)

The idea: ten emotion stickers of one original character, Lorenzo the llama (cream-white fur, a tiny tilted golden crown, a striped red-and-turquoise poncho, watercolor style). The model is Sana 1600M 1024px. The run is one Nebius Job: one startup, one model load, ten generations.

Files in this folder:

| File | What it does |
|---|---|
| `mascot_worker.py` | The worker inside the Job: loads Sana, generates 10 PNGs, writes `metrics.json` and `assets.zip` to the bucket |
| `compute_cost.py` | Runs locally: splits the run into a fixed part and a per-asset part, projects the cost per asset at N = 1…1000 |

The prompts (the character and the ten emotions) are at the top of `mascot_worker.py`, in `CHARACTER` and `SCENES`. After changing them, check locally: `uv run --project ../../course python mascot_worker.py --dry-run --out /tmp/hw1-dry`.

---

## 0. Setup (once)

Run every command from `homework/hw1`.

```bash
cd ~/Development/datatalks-ai-media/homework/hw1
```

```bash
export PATH="$HOME/.nebius/bin:$PATH"
```

Jobs run in the region of the project you pass with `--parent-id`. Not every region has H100s: check with `nebius compute platform list --parent-id <project-id>`. Preemptible H100s were available in **eu-north1**. Find that project's ID:

```bash
nebius iam v2 project list --parent-id <tenant-id> | grep -B1 -A1 eu-north1
```

Set the variables for this terminal session:

```bash
export PROJECT_ID=<id of the eu-north1 project, project-...>
export BUCKET=<unique-bucket-name>
export RUN_ID=hw1-$(date -u +%Y%m%dT%H%M)
export WORKER_IMAGE=docker.io/mnrozhkov/santa-worker:v0.1.0
```

- `--parent-id` takes the project **ID** (`project-...`), not its name. With a name the CLI fails with `invalid type` and then `PermissionDenied`.
- `WORKER_IMAGE` is the course's public worker image from lesson 04, with the full `v0.1.0` tag. It already has PyTorch, diffusers and the course's `/app/common.py` and `/app/models.py`, which the worker imports. No Docker build needed.

## 1. The bucket and the script in it

1. Create a bucket in eu-north1:
   ```bash
   nebius storage bucket create --name "$BUCKET" --parent-id "$PROJECT_ID"
   ```
   The web console works too: Storage → Object Storage → Create bucket, in the eu-north1 project.
2. **`--volume` needs the bucket ID (`storagebucket-...`), not its name.** With the name the Job fails with `unsupported volume source type`. The ID is on the bucket's page, or:
   ```bash
   nebius storage bucket list --parent-id "$PROJECT_ID" | grep -E " (id|name): "
   ```
   ```bash
   export BUCKET_ID=<storagebucket-...>
   ```
3. Upload `mascot_worker.py` to the bucket's `code/` folder in the web console (bucket → Add → Upload). Its key is `code/mascot_worker.py`. The Job mounts the bucket root at `/data`, so inside the Job it's `/data/code/mascot_worker.py`.

Storing ~20 MB costs next to nothing. The bucket can stay for HW3.

## 2. The price, right before the run

Spot prices can change every 15 minutes and aren't capped. Save a snapshot for the cost calculation:

```bash
mkdir -p runs/$RUN_ID && curl -s https://api.nebius.cloud/billing/v1alpha1/spot-price > runs/$RUN_ID/spot-price.json
```

```bash
python3 -c "import json;[print(i['region'],i['price']['value'],i['price']['unitTitle'],i['effectiveTime']) for i in json.load(open('runs/$RUN_ID/spot-price.json'))['items'] if i['computeInstance']['platform']=='gpu-h100-sxm']"
```

On 2026-11-27 it was $0.79 per GPU-hour in eu-north1, the same as the project's dashboard in the console showed.

## 3. The Job: dry run first, then the real one

```bash
nebius ai job create --dry-run --parent-id "$PROJECT_ID" --name "$RUN_ID" --image "$WORKER_IMAGE" \
  --platform gpu-h100-sxm --preset 1gpu-16vcpu-200gb \
  --preemptible --follows-spot-price \
  --timeout 1h --restart-policy never \
  --volume "$BUCKET_ID:/data:rw" \
  --container-command bash --args "-c 'python /data/code/mascot_worker.py --out /data/hw1/$RUN_ID --region eu-north1 --platform gpu-h100-sxm --preset 1gpu-16vcpu-200gb --billing preemptible'"
```

A good dry run prints `Job validation succeeded; no resource was created.` Then run the same command without `--dry-run`. It prints the Job ID; keep it:

```bash
export JOB_ID=<ID from the output>
```

The flags:
- `--preemptible --follows-spot-price`: a spot H100 at the current price, with no cap. If Nebius takes the GPU back, the Job ends in `ERROR`: run it again with a new `RUN_ID`.
- `--timeout 1h`: the hard stop (the CLI doesn't accept less than an hour). The run itself takes about 5 minutes.
- `--restart-policy never`: a failed run fails once, it doesn't loop.
- `--volume "$BUCKET_ID:/data:rw"`: the bucket is mounted at `/data`. The script is read from there and the results are written there.

Expected cost: ~5–12 min × $0.79/h ≈ **$0.07–0.16**. Even a Job hanging until the timeout costs about $0.80 at that price.

## 4. Watch it

```bash
nebius ai job get "$JOB_ID"
```

```bash
nebius ai job logs "$JOB_ID" --follow
```

`--follow` keeps waiting after the Job ends: press **Ctrl+C** to get the prompt back.

The states go `PROVISIONING → STARTING → IMAGE_PULLING → RUNNING → COMPLETED`. The log from our run:

```text
12:16:30 10 scenes, out: /data/hw1/hw1-20261127T1151
12:18:01 model loaded in 91.6 s       # ~10 GB of weights downloaded + loaded onto the GPU
12:18:08 asset 1/10 happy 6.09 s      # the first asset is slower: warm-up
12:18:09 asset 2/10 laughing 0.65 s
...
12:18:15 median 0.65 s per asset; finished: /data/hw1/hw1-20261127T1151
```

The `unauthenticated requests to the HF Hub` warning is harmless: Sana is public, the download just runs without the higher rate limits.

- Stuck in `PROVISIONING`, then `ERROR` with `NotEnoughResources`: no free spot H100s. Wait and retry, or use `--on-demand` in place of `--preemptible --follows-spot-price`. That's the regular price, ~$4.50/h on 2026-11-15, about $0.40–0.90 for this run.
- `can't open file '/data/code/mascot_worker.py'`: the script isn't at that key in the bucket.

## 5. Collect the results

Once the state is `COMPLETED`, save the Job's timestamps. The startup is computed from them:

```bash
nebius ai job get "$JOB_ID" --format json > runs/$RUN_ID/job.json
```

The Nebius CLI can't download objects, so use the web console: bucket → `hw1/<RUN_ID>/` → `assets.zip` → ⋮ → Download. Unpack it into the run folder:

```bash
unzip ~/Downloads/assets.zip -d runs/$RUN_ID/
```

The folder should hold ten `scene-*.png`, `metrics.json`, `job.json` and `spot-price.json`. `runs/` is git-ignored (`job.json` holds project and bucket IDs); the files to publish go to `results/`.

## 6. Clean up: required

```bash
nebius ai job list --parent-id "$PROJECT_ID"
```

- No Job should be `RUNNING` or `PROVISIONING`. A finished Job (`COMPLETED` or `ERROR`) doesn't bill: its VM is deleted automatically.
- This path creates no DevLab or Endpoint. If you created anything else, stop and delete it.
- The next day, check **Billing → Usage**: nothing should still be billing.

## 7. Cost

```bash
uv run --project ../../course python compute_cost.py runs/$RUN_ID --price-per-hour <H100 spot price from step 2>
```

The script computes:
- **startup** = the Job's `created_at → started_at` (machine start + image pull);
- **load** = `load_s` from `metrics.json` (Sana download + load onto the GPU);
- **time per asset** = the median of the ten generations (Q6);
- `F = price/s × (startup + load)`, `c = price/s × median`, and the cost per asset at N = 1000 is `F/1000 + c` (Q7).

It prints the result and writes `cost.json` to the run folder. Our numbers are in [README.md](README.md).
