# Odometry from papers to real data: OpenVINS and VINS-Mono (combination 21)

Course: Introduction to Robotics and Intelligent Systems, BSc Software Engineering, Addis Ababa University
Student: Hemen Solomon UGR/1728/16
Papers: [8] OpenVINS (Geneva et al., ICRA 2020) and [10] VINS-Mono (Qin et al., T-RO 2018). Replicated: OpenVINS.

Screen recording (EuRoC run): https://youtu.be/NLX_TVWwkRQ
Screen recording (handheld run, Part 5): https://youtu.be/rEoSEbltGBA

## Result in short

**EuRoC (Part 3).** OpenVINS (ROS 2 Humble), run in mono mode on EuRoC V1_01_easy, gave an absolute pose error of **0.947 m RMSE** against the ground truth (2781 matched poses, SE(3) alignment). The paper reports 0.058 m for mono SLAM (ten-run mean). This is a single run.

**Handheld walk (Part 5).** On a closed outdoor loop recorded with an iPhone 13, OpenVINS gave an end-point error of **0.602 m over 38.38 m (1.57%)**. This is a single run without ground truth.

Limitations, stated plainly:

- The default stereo configuration diverged on every sequence tried (cause unknown). Mono mode was used instead (launch arguments `max_cameras:=1 use_stereo:=false`).
- Mono mode is not a reliable fix: later mono runs also diverged (for example 68,513 m and 727 m travelled according to the OpenVINS log).
- 12 of the 13 recorded estimate files contain a backward jump in their timestamps (cause unknown), so their error values are not used. Only `results/v101_mono` passed the check. See `results/all_runs_check/check_tum_all_runs.txt` and `docs/lab_notes.md`.
- The original V1_01_easy ground truth has incorrect orientation (the OpenVINS authors recalculated it). The original file was used here.

## Repository contents

| Folder | Content |
|---|---|
| `config/` | the unchanged OpenVINS euroc_mav configuration files, code commit, system info, package versions |
| `scripts/` | `run_one.sh` (one run), `check_tum.py` (timestamp check), `eval_run2.sh` (ATE, RPE and plots with evo) |
| `results/v101_mono/` | the valid run: estimate, ground truth (TUM format), evo outputs, plots, OpenVINS log |
| `results/all_runs_check/` | timestamp check of every recorded estimate |
| `figures/` | RViz screenshot |
| `part5/` | handheld experiment: scripts, configuration, estimate, log, plot, RViz screenshot |
| `docs/lab_notes.md` | log of the EuRoC work: setup, dates, runs, problems and what was tried |

## Reproduce the run

Tested on: Windows 11 with Ubuntu 22.04.5 on WSL2, Intel Core i5-13500H, 16 GB RAM (7.6 GiB in WSL), no GPU, ROS 2 Humble.

### 1. Prerequisites

ROS 2 Humble (desktop install with colcon, rviz2, cv_bridge, image_transport), then:

```bash
sudo apt install -y libceres-dev libboost-all-dev libeigen3-dev python3-venv unzip git
python3 -m venv ~/evo_venv && ~/evo_venv/bin/pip install evo
python3 -m venv ~/rosbags_venv && ~/rosbags_venv/bin/pip install rosbags
```

(Versions used are in `config/evo_venv_packages.txt` and `config/rosbags_venv_packages.txt`.)

### 2. Build OpenVINS at the tested commit

```bash
mkdir -p ~/ov_ws/src && cd ~/ov_ws/src
git clone https://github.com/rpng/open_vins.git
cd open_vins && git checkout 69488123ed9362dd44b6f28e7f4680abbff1442b   # latest commit 2025-11-30
cd ~/ov_ws && source /opt/ros/humble/setup.bash
MAKEFLAGS="-j2" colcon build --executor sequential --cmake-args -DCMAKE_BUILD_TYPE=Release
```

The build took 18 min 43 s. Warnings in four packages are expected.

### 3. Data

The OpenVINS download links for the ROS 2 bags were dead, so the original EuRoC data is used.

```bash
mkdir -p ~/datasets/euroc_raw ~/runs ~/results/v101
# download "Vicon Room 1 Datasets" (ZIP, 5762 MB) from the ETH Research Collection:
# https://www.research-collection.ethz.ch/bitstreams/02ecda9a-298f-498b-970c-b7c44334d880/download
# save it as ~/datasets/euroc_raw/vicon_room1.zip
cd ~/datasets/euroc_raw && unzip vicon_room1.zip

# ROS 1 bag -> ROS 2 bag (metadata version 8 is required for Humble)
~/rosbags_venv/bin/rosbags-convert --src ~/datasets/euroc_raw/vicon_room1/V1_01_easy/V1_01_easy.bag --dst ~/datasets/V1_01_easy --dst-version 8

# ground truth -> TUM format
unzip -o ~/datasets/euroc_raw/vicon_room1/V1_01_easy/V1_01_easy.zip -d ~/datasets/V1_01_gt
cd ~/results/v101
~/evo_venv/bin/evo_traj euroc ~/datasets/V1_01_gt/mav0/state_groundtruth_estimate0/data.csv --save_as_tum
```

### 4. Run OpenVINS (mono) and record the estimate

```bash
cp scripts/run_one.sh scripts/check_tum.py ~/ && chmod +x ~/run_one.sh
~/run_one.sh V1_01_easy mytag
```

`run_one.sh` stops leftover processes, starts OpenVINS (`ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav max_cameras:=1 use_stereo:=false`), records `/ov_msckf/poseimu` to `~/runs/mytag`, and plays the bag (`/cam0/image_raw` and `/imu0`). It takes about 3 minutes. For the RViz view, start `rviz2 -d ~/ov_ws/src/open_vins/ov_msckf/launch/display_ros2.rviz` in another terminal first.

### 5. Evaluate

```bash
bash scripts/eval_run2.sh mytag ~/results/v101/data.tum
```

The script converts the recording to TUM format, refuses to evaluate a file with backward timestamp steps, and otherwise runs `evo_ape` (APE) and `evo_rpe` (segments of 2, 4 and 8 m) with SE(3) Umeyama alignment and saves the plots in `~/results/mytag`.

### 6. What to expect

In my setup most runs fail the timestamp check, so several attempts may be needed. A passing run gave: 2800 poses, path length 64.645 m (ground truth 58.592 m), APE RMSE 0.947 m (mean 0.700, median 0.474, max 2.453), RPE RMSE 0.411 m at 2 m, 0.586 m at 4 m, 0.943 m at 8 m.

Run-to-run variation is expected; the OpenVINS paper averages ten runs.

## Part 5: handheld camera experiment

The walk was recorded by my partner with an iPhone 13 and the PhoneVIO app (https://github.com/BeneJung/phonevio-app). The raw recording is not included in this repository (size and privacy), so steps below need your own recording made with the same app.

```bash
mkdir -p ~/part5
cp part5/*.py part5/run_walk.sh ~/part5/
cd ~/part5
# unzip your PhoneVIO recording here, then set src in to_bag.py to its folder name
source /opt/ros/humble/setup.bash
python3 to_bag.py          # writes walk_bag: 20 Hz 640x480 images and about 100 Hz IMU
python3 make_config.py     # writes ~/part5/config from the OpenVINS euroc_mav files
bash run_walk.sh walk1     # start RViz first to watch the path
~/evo_venv/bin/evo_traj bag2 walk1 /ov_msckf/poseimu --save_as_tum
mv ov_msckf_poseimu.tum walk1.tum
~/evo_venv/bin/python eval_walk.py walk1.tum
```

The intrinsics in `make_config.py` and the camera-IMU rotation belong to the phone and recording used here. The rotation was estimated by matching the gyroscope to the phone's own pose data; translation and time offset were set to zero, distortion to zero, and the IMU noise values are assumed. For another recording, replace the intrinsics with its own.

The recorded poses had one backward timestamp step, so `eval_walk.py` sorts them by time before measuring.

## Known problems

The problems of the EuRoC work, with symptoms, checks and fixes, are in `docs/lab_notes.md` (dead download links, rosbag metadata version, stereo divergence, timestamp jumps in recordings, evaluation script issues). The problems of the handheld experiment are in Appendix A of the report.
