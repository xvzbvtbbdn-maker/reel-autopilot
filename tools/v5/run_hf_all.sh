#!/bin/bash
# renders the four scheduled reels with the HyperFrames text layer (23/12): picture+mix, then text layer + check
cd /home/claude/v5
for r in d38_regalo_omaggio d39_carne_magra d40_regalo_riciclato d41_cinque_dollari; do
  echo "== $r $(date +%H:%M:%S)"
  python3 render5.py specs/$r.py --base > /tmp/hf_$r.base.log 2>&1 || { echo "base FAILED $r"; continue; }
  python3 hf5.py specs/$r.py --check --out /mnt/user-data/outputs/v5/${r}_hf.mp4 > /tmp/hf_$r.log 2>&1 || { echo "hf FAILED $r"; continue; }
  echo "ok $r $(date +%H:%M:%S)"
done
echo "== tutto finito $(date +%H:%M:%S)"
