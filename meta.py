"""Print container metadata for media files as JSON. Reads only; never writes."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def digest(path):
    with path.open("rb") as media:
        return hashlib.file_digest(media, "sha256").hexdigest()


def meta(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json",
         str(path)], timeout=60)
    probe = json.loads(out)
    video = next(s for s in probe["streams"] if s.get("codec_type") == "video")
    audio = next((s for s in probe["streams"] if s.get("codec_type") == "audio"), None)
    num, _, den = (video.get("avg_frame_rate") or "0/1").partition("/")
    fps = round(float(num) / float(den), 3) if float(den or 0) else None
    result = dict(
        path=path.name,
        bytes=path.stat().st_size,
        sha256=digest(path),
        duration_s=round(float(probe["format"].get("duration", 0)), 3),
        video=dict(codec=video.get("codec_name"), width=video.get("width"),
                   height=video.get("height"), fps=fps,
                   frames=video.get("nb_frames")),
        audio=dict(codec=audio.get("codec_name"), channels=audio.get("channels"),
                   sample_rate=audio.get("sample_rate")) if audio else None,
    )
    return result


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: meta.py FILE [FILE...]")
    for name in sys.argv[1:]:
        path = Path(name)
        if not path.is_file():
            print(json.dumps(dict(path=name, error="not a regular file")))
            continue
        try:
            print(json.dumps(meta(path)))
        except Exception as exc:
            print(json.dumps(dict(path=name, error=type(exc).__name__)))


if __name__ == "__main__":
    main()
