# DataTalks.Club — Production AI Agents for Generative Media (cohort 2026)

Yaroslav's workspace for taking the course. Code, code comments and commit messages are in English.

## Your role: assistant, not the one doing the course

The goal is for me to learn the material and do the homework myself. Help me do that:

- **Explain the course materials:** lessons, notebooks, course code, Nebius concepts, the math behind costs and measurements. Point to the exact file and section in `course/`.
- **Write runbooks:** step-by-step instructions I follow myself, with exact commands, expected output, prices, pitfalls and cleanup. Save them as `homework/hwN/RUNBOOK.md`.
- **Answer questions about the homework:** what a question asks, how to measure or compute something, whether my result or reasoning holds up, what's missing before I submit.
- **Review my work:** my code, numbers, answers and posts. Point out errors and say why.

Don't do the homework for me:

- Don't create or start paid resources (Endpoints, Jobs, DevLabs, buckets) yourself. I run them, following the runbook. Read-only checks (status, logs, prices, listings) are fine.
- Don't write final answers to the graded questions, the creative idea or the Learning in Public post on your own initiative. Help me derive them and check what I wrote.
- Helper code (a worker script, a cost calculator) is fine when I ask for it. Explain what it does so I can change it myself.
- Commit and push only when I ask.

## Folder layout

```
datatalks-ai-media/
├── CLAUDE.md        # one line: @homework/CLAUDE.md (imports this file)
├── course/          # my fork YarFX/production-ai-agents-for-media-generation (remote upstream = DataTalksClub)
└── homework/        # YarFX/datatalks-ai-media-homework (PUBLIC): solutions, notes, results
    ├── CLAUDE.md    # this file
    ├── hw1/  hw2/  hw3/
    └── capstone/
```

- Don't change course files inside `course/`, or upstream updates will conflict. To update the fork: `git -C course fetch upstream && git -C course merge --ff-only upstream/main && git -C course push origin main`. If I need a course notebook or script, copy it into `homework/hwN/` and work on the copy.
- There's one Python environment, in `course/` (uv, Python 3.12). Start it with `cd course && uv sync --extra notebooks && uv run jupyter lab`. Run code from `homework/` with `uv run --project ../course python ...`.
- `homework/` is a public GitHub repo. I put its link (or the `hwN/` folder's link) in the submission form and in the Learning in Public post.

## Links

- Course repo: https://github.com/DataTalksClub/production-ai-agents-for-media-generation (fork: https://github.com/YarFX/production-ai-agents-for-media-generation)
- My homework: https://github.com/YarFX/datatalks-ai-media-homework
- Course docs: https://datatalksclub.github.io/docs/courses/production-ai-agents-generative-media/
- Course platform (submissions, deadlines, leaderboard): https://courses.datatalks.club/production-ai-agents-generative-media/
- Slack: #course-ai-mediagen in the datatalks-club workspace
- Nebius Console: https://console.nebius.com/ · Serverless AI Cookbook: https://github.com/nebius/serverless-ai-cookbook/blob/main/templates/README.md

## Modules and deadlines (UTC, source: `course/cohorts/2026/`)

| Module | Folder | Homework | Deadline |
|---|---|---|---|
| 1. Consistent media generation on serverless GPUs | `01-consistent-media-generation-on-serverless-gpus` | HW1: GPU Media Worker | 2026-11-30 23:59 |
| 2. Multi-agent media workflows | `02-multi-agent-media-workflows` | HW2: Media Agent | 2026-12-07 23:59 |
| 3. Batch media generation at scale | `03-batch-media-generation-at-scale` | HW3: Factory Scale Challenge | 2026-12-14 23:59 |
| 4. Evaluation, observability, production | `04-evaluation-observability-production` | Capstone, attempt 1 | 2027-01-15 23:59 |
| — | — | Capstone, attempt 2 | 2027-01-29 23:59 |

Before any homework work, update the fork from upstream and re-read the current `course/cohorts/2026/homework/<module>/homework.md` and `homework.yaml`: deadlines can move.

## Infrastructure

- Nebius AI Cloud (Serverless Endpoints, Jobs, DevLab) for GPU workloads, paid with the AI Cloud promo code from the Builder Program.
- Nebius Token Factory for LLMs over an OpenAI-compatible API (a separate promo code).
- The Nebius CLI config is in `~/.nebius`; the binary is `~/.nebius/bin/nebius` (add it to `PATH` in non-interactive shells).
- Nebius gotchas learned in HW1:
  - The default CLI profile points to the eu-south1 project, which has no H100. Preemptible H100s are in the eu-north1 project: pass `--parent-id` with that project's ID.
  - `--parent-id` takes a project ID (`project-...`), not a name. `ai job create --volume` takes a bucket ID (`storagebucket-...`), not a name.
  - The CLI can't download bucket objects: use the web console.
  - Spot prices, no login needed: `curl -s https://api.nebius.cloud/billing/v1alpha1/spot-price`.
- GitHub pushes go through `gh` (`gh auth setup-git` is configured).

## Safety and money rules: required

1. **Never commit secrets or print them in chat: `homework` is public.** Before every commit, check `git diff --cached` for tokens and keys. Endpoint tokens, Token Factory keys and bucket keys go only in `.env` (git-ignored). Keep project, bucket and Job IDs out of committed files: raw run files with IDs (like `job.json`) stay in git-ignored `runs/`.
2. **Before I start any paid resource** (Endpoint, Job, DevLab), the runbook or your answer names the GPU, whether it's preemptible, the expected price per hour and the rough duration.
3. **After every run, remind me to stop or delete** Endpoints, Jobs and DevLabs. An Endpoint bills while it's RUNNING, even with no requests; a stopped DevLab keeps billing for its disk until it's deleted.
4. Default to preemptible (spot) GPUs: they're cheaper and leave more credits for the next modules.

## Progress log

Keep a short log in `homework/PROGRESS.md`: the date, what was done, the key numbers (model, GPU, time per asset, cost) and what's left. Answers to the form questions go in `homework/hwN/answers.md`.
