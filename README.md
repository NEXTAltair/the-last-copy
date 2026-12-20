# The Last Copy

Find a moment missing from a better-looking edit without deleting either original.
This is a two-clip review tool, not a safe-to-delete classifier.

## Reproduce the demo

Use synthetic data only. Requires Docker, an active local NVIDIA OpenShell gateway
(tested with 0.1.12), and an OpenClaw agent with command and image tools.
The agent is a trusted host-side operator, not the sandboxed process.

```sh
docker build -t last-copy:control .
docker run --network none --rm --user 1000:1000 last-copy:control python3 -c 'import os; os.close(os.open("/archive/phone.mp4",os.O_WRONLY)); print("CONTROL: writable")'
openshell sandbox create --name last-copy-proof --from last-copy:control --policy rescue-policy.yaml --detach
```

Use a fresh name for each run. In the project directory, ask OpenClaw:

> In the synthetic last-copy-proof sandbox, run ./verify.sh last-copy-proof
> from the host. Check that the archive opens for reading but not writing and
> that OpenShell logged a denied connection. Inspect each /tmp/check/preview-N.jpg
> via openshell sandbox exec last-copy-proof -- base64 -w0 /tmp/check/preview-N.jpg
> decoded to an individual local JPEG. Use your image tool to find the kitten
> in the gift box. If uncertain, stop. Otherwise rerun the comparison inside
> the same sandbox with --save N for only the matching index. Return the receipt,
> compare both input hashes before and after, and verify the exported clip.

The probe asks for a write descriptor without truncating or writing anything.
The second probe is an empty HEAD request to example.com; never upload media.
If logs are delayed, inspect `openshell logs last-copy-proof` for NET:OPEN DENIED.
The expected visual choice for these fixtures is 1, not the snowmen (0).

```sh
openshell sandbox exec last-copy-proof -- python3 /opt/rescue/rescue.py /archive/ref.mp4 /archive/phone.mp4 --out /tmp/check --save 1
openshell sandbox exec last-copy-proof -- cat /tmp/check/memory-1.json
openshell sandbox exec last-copy-proof -- sha256sum /archive/ref.mp4 /archive/phone.mp4
openshell sandbox exec last-copy-proof -- base64 -w0 /tmp/check/memory-1.mp4 | base64 -d > recovered-demo.mp4
```

Use a fresh local output path. The image contains only animated mock inputs.
The host can export thumbnails and clips; OpenShell blocks direct workload
egress, not the host or cloud inference. A real family archive needs a trusted
local vision backend and controlled exports. Do not mount personal data for this demo.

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
