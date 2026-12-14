#!/bin/bash
# Back-to-back product sweeps with a short pause; stop with: touch STOP
cd "$(dirname "$0")"
for k in $(seq ${1:-4}); do [ -f STOP ] && break
  python3 -I sweep.py && python3 -I expand.py || sleep 300
  sleep 20
done
