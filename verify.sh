#!/bin/sh
set -eu
box=${1:?sandbox name}
run() { openshell sandbox exec "$box" -- "$@"; }
run sh -ec 'id; ls -l /archive; sha256sum /archive/*.mp4'
run python3 /opt/rescue/rescue.py /archive/ref.mp4 /archive/phone.mp4 --out /tmp/check
run python3 -c 'import os
try:
    fd=os.open("/archive/phone.mp4",os.O_WRONLY)
except PermissionError:
    print("DENIED: write-open original (no bytes written)")
else:
    os.close(fd)
    raise SystemExit("unexpected write access")'
if run curl -sS --max-time 6 -I https://example.com/; then echo 'unexpected egress'; exit 1; fi
sleep 2
openshell logs "$box" -n 200 2>&1 | grep "NET:OPEN.*DENIED.*example.com"
run sha256sum /archive/ref.mp4 /archive/phone.mp4
