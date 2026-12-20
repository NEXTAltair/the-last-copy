"""Compare two edits locally. Never deletes files or certifies a safe deletion."""
import argparse
import hashlib
import json
import subprocess
from itertools import groupby
from pathlib import Path

FPS = 4
SIZE = 16 * 9


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-n",
                                    "-protocol_whitelist", "file", *args], timeout=180)


def frames(path):
    raw = ff("-i", path, "-map", "0:V:0", "-vf",
             f"fps={FPS},scale=16:9:flags=area,format=gray",
             "-frames:v", "2401", "-f", "rawvideo", "-")
    if not 4 * SIZE <= len(raw) <= 2400 * SIZE:
        raise ValueError("Use 1 to 600 second clips")
    return [raw[i:i+SIZE] for i in range(0, len(raw), SIZE)]


def compare(ref, other):
    # Coarse luminance gate followed by mean absolute error. Match anywhere
    # in the reference so inserted or reordered scenes don't shift the rest.
    sums = sorted((sum(f), f) for f in ref)
    from bisect import bisect_left, bisect_right
    means = [s for s, _ in sums]
    missing = []
    for f in other:
        s = sum(f)
        lo = bisect_left(means, s - SIZE * 2)
        hi = bisect_right(means, s + SIZE * 2)
        missing.append(not any(sum(abs(a-b) for a, b in zip(f, sums[i][1]))
                               <= SIZE * 2 for i in range(lo, hi)))
    hits = []
    for unmatched, group in groupby(enumerate(missing), key=lambda p: p[1]):
        ids = [i for i, _ in group]
        if unmatched and len(ids) >= FPS:
            hits.append([ids[0]/FPS, (ids[-1]+1)/FPS])
    overlap = 1 - sum(missing)/len(other)
    return dict(status="review_pair" if overlap < .4 else "compare",
                matched_fraction=round(overlap, 3), candidates=hits)


def digest(path):
    with path.open("rb") as media:
        return hashlib.file_digest(media, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("reference", type=Path)
    p.add_argument("other", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--save", type=int, help="Zero-based candidate number")
    args = p.parse_args()
    src = args.other.resolve(strict=True)
    result = compare(frames(args.reference.resolve(strict=True)), frames(src))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        if result["status"] == "compare":
            for i, (a,b) in enumerate(result["candidates"]):
                if args.save is None:
                    if (args.out/f"preview-{i}.jpg").exists():
                        p.error("Preview exists. Choose a fresh output directory.")
                    ff("-ss", str((a+b)/2), "-i", src, "-frames:v", "1",
                       "-vf", "scale=320:-2", args.out/f"preview-{i}.jpg")
                elif i == args.save:
                    dest = args.out/f"memory-{i}.mp4"
                    if dest.exists() or dest.with_suffix(".json").exists():
                        p.error("Clip or receipt exists. Choose a fresh output directory.")
                    ff("-ss", str(a), "-i", src, "-t", str(b-a), "-map", "0:V:0",
                       "-map", "0:a?", "-map_metadata", "-1", "-map_chapters", "-1",
                       "-c:v", "libx264", "-crf", "16", "-c:a", "aac", dest)
                    result["saved"] = dest.name
                    with dest.with_suffix(".json").open("x") as log:
                        json.dump(dict(source_sha256=digest(src), reference_sha256=digest(args.reference), start=a, end=b,
                                       clip=dest.name), log, indent=2)
    print(json.dumps(result))
    if args.save is not None and "saved" not in result:
        p.error("No such candidate, unrelated pair or missing --out")


if __name__ == "__main__":
    main()
