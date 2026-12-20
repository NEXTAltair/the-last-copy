FROM nvcr.io/nvidia/base/ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg python3 curl ca-certificates && rm -rf /var/lib/apt/lists/*
COPY fixture.py rescue.py /opt/rescue/
RUN python3 /opt/rescue/fixture.py /archive && chmod 755 /archive && chown 1000:1000 /archive/*.mp4 && chmod 644 /archive/*.mp4
