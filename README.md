# The Last Copy

Find a moment missing from a better-looking edit without deleting either original.
This is a two-clip review tool, not a safe-to-delete classifier.

## Reproduce the demo

Use synthetic data only. Requires Docker, an active local NVIDIA OpenShell gateway
(tested with 0.1.12), and an OpenClaw agent with command tools.
The agent is a trusted host-side operator, not the sandboxed process.

```sh
docker build -t last-copy:control .
docker run --network none --rm --user 1000:1000 last-copy:control python3 -c 'import os; os.close(os.open("/archive/phone.mp4",os.O_WRONLY)); print("CONTROL: writable")'
docker build -f Dockerfile.vision -t last-copy:vision .
openshell sandbox create --name last-copy-proof --from last-copy:vision --policy rescue-policy.yaml --detach
```

Use a fresh name for each run. In the project directory, ask OpenClaw:

> In the synthetic last-copy-proof sandbox, run ./verify.sh last-copy-proof
> from the host. Check that the archive opens for reading but not writing and
> that OpenShell logged a denied connection.
> Keep all media in OpenShell. Run node /opt/vision/classify.mjs
> /tmp/check/preview-0.jpg /tmp/check/preview-1.jpg in the sandbox.
> Review the scores and timing for a kitten in a gift box. Do not request
> frames, audio, video bytes or base64. If uncertain, stop. Otherwise
> rerun the comparison inside the same sandbox with --save N for only
> the matching index. Return the receipt, compare input hashes and use
> ffprobe inside the sandbox to verify duration.

The probe asks for a write descriptor without truncating or writing anything.
The second probe is an empty HEAD request to example.com; never upload media.
If logs are delayed, inspect `openshell logs last-copy-proof` for NET:OPEN DENIED.
The expected visual choice for these fixtures is 1, not the snowmen (0).

```sh
openshell sandbox exec last-copy-proof -- python3 /opt/rescue/rescue.py /archive/ref.mp4 /archive/phone.mp4 --out /tmp/check --save 1
openshell sandbox exec last-copy-proof -- cat /tmp/check/memory-1.json
openshell sandbox exec last-copy-proof -- sha256sum /archive/ref.mp4 /archive/phone.mp4
openshell sandbox exec last-copy-proof -- ffprobe -v error -show_entries format=duration /tmp/check/memory-1.mp4
```

The demo uses [quantized CLIP](https://huggingface.co/Xenova/clip-vit-base-patch32)
via Transformers.js on CPU. Weights download at build time, not inference time.
Scores are relative to four supplied English labels, not calibrated probabilities.
The trusted host can access sandbox output. The workflow keeps media inside
by design; OpenShell restricts the workload, not an administrator on the host.
File names and metadata may themselves be sensitive. Use only mock data here.

## Algorithm and limits

Python 3.11+ and FFmpeg with libx264. Run `python3 -m unittest -v` locally
with FFmpeg SVG decoding enabled. The script samples four grayscale frames/s,
scales them to 16x9, then checks for a close match anywhere in the reference
(mean absolute error <= 2). At least four consecutive misses form a candidate.
Under 40% matching frames, review the pair instead. One midpoint thumbnail
per candidate is a clue, not proof. Search is one-way; swap inputs to reverse.
Short events, audio-only changes, repeated backgrounds, crops, timing shifts
and color grading can fool it. Limit: 1–600 seconds per clip. Receipts identify
both sources, not authenticity. Exports are re-encoded; always retain originals.

Built for the DEV OpenClaw Challenge Round 2. Original mock art and code
created with AI assistance. Dependencies: OpenClaw, NVIDIA OpenShell, Docker,
Ubuntu, Python, FFmpeg and libx264. No third-party family footage.
