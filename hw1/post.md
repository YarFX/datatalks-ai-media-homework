# Learning in Public — draft (LinkedIn)

Attach: `results/sticker-pack-grid.jpg`

```text
Completed Module 1 of Production AI Agents for Generative Media!

I ran Sana 1600M as a batch Job on a preemptible H100 on Nebius Serverless AI and generated a 10-emotion sticker pack for Lorenzo, an original vain little llama with a golden crown (attached).

It takes 0.65 s to generate one 1024×1024 sticker (median of 10).
At 1000 assets, one costs about $0.0002.

The surprise: generation is the cheap part. Starting the machine and loading the model took 265 s; all ten stickers took 12 s. So ten stickers cost almost the same as one — batching and caching weights are where the money is.

On consistency: the crown, poncho and fur stayed put in all ten. Facial emotions mostly worked; gestures (a hoof on the chin, a facepalm) did not. A prompt and a seed describe a character, they don't lock its pose.

The idea: I love the comic energy of an over-dramatic llama, and a sticker pack is a quick test of whether one character survives ten different prompts.

My code: https://github.com/YarFX/datatalks-ai-media-homework/tree/main/hw1

@DataTalksClub @Nebius
```
