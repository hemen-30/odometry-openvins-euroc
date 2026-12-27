#!/bin/bash
# usage: bash eval_run2.sh TAG GROUND_TRUTH_TUM
# example: bash eval_run2.sh v101_b ~/results/v101/data.tum
# Needs: ~/runs/TAG (recorded bag), ~/evo_venv, ~/check_tum.py

export MPLBACKEND=Agg
TAG=$1
GT=$(eval echo "$2")
EVO=$HOME/evo_venv/bin

if [ -z "$TAG" ] || [ -z "$GT" ]; then
  echo "usage: bash eval_run2.sh TAG GROUND_TRUTH_TUM"; exit 1
fi
if [ ! -d "$HOME/runs/$TAG" ]; then
  echo "no recording found at ~/runs/$TAG"; exit 1
fi

source /opt/ros/humble/setup.bash
mkdir -p "$HOME/results/$TAG" && cd "$HOME/results/$TAG" || exit 1

# 1. convert the recorded estimate to a TUM text file
rm -f ov_msckf_poseimu.tum
timeout 180 $EVO/evo_traj bag2 "$HOME/runs/$TAG" /ov_msckf/poseimu --save_as_tum < /dev/null > traj_convert.txt 2>&1
cp "$GT" data.tum

# 2. integrity check: the file must have no backward timestamp steps
CHK=$($EVO/python "$HOME/check_tum.py" ov_msckf_poseimu.tum)
echo "$CHK"
BACK=$(echo "$CHK" | sed -E 's/.*backward steps: ([0-9]+).*/\1/')
if [ "$BACK" != "0" ]; then
  echo "INVALID: this file has backward timestamp steps. Not evaluated."
  exit 1
fi
grep -E "path length" traj_convert.txt

# 3. ATE, RPE and plots (reference first, estimate second, SE(3) alignment)
#    old results are removed first so evo never stops to ask "overwrite?"
rm -f ape.pdf traj_xy.pdf ape.txt rpe_*.txt traj_plot.txt
timeout 180 $EVO/evo_ape tum data.tum ov_msckf_poseimu.tum --align --verbose --save_plot ape.pdf < /dev/null > ape.txt 2>&1
for d in 2 4 8; do
  timeout 180 $EVO/evo_rpe tum data.tum ov_msckf_poseimu.tum --align --delta $d --delta_unit m --verbose < /dev/null > rpe_$d.txt 2>&1
done
timeout 180 $EVO/evo_traj tum ov_msckf_poseimu.tum --ref data.tum --align --plot_mode xy --save_plot traj_xy.pdf < /dev/null > traj_plot.txt 2>&1

# 4. summary (evo separates names and numbers with a TAB, so match any whitespace)
echo "----- $TAG -----"
echo "APE (m):"
grep -E "^[[:space:]]+(rmse|mean|median|std|min|max)[[:space:]]" ape.txt
for d in 2 4 8; do
  echo "RPE over $d m (m):"
  grep -E "^for delta|^Compared" rpe_$d.txt
  grep -E "^[[:space:]]+(rmse|mean|max)[[:space:]]" rpe_$d.txt
done
echo "$TAG ape_rmse: $(grep -E '^[[:space:]]+rmse[[:space:]]' ape.txt | awk '{print $2}')" >> "$HOME/results/summary.txt"
echo "files in ~/results/$TAG: ape.pdf traj_xy.pdf ape.txt rpe_*.txt"
