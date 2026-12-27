# Odometry assignment: lab notes (combination 21)

- Papers: [8] OpenVINS (Geneva et al., ICRA 2020) and [10] VINS-Mono (Qin et al., T-RO 2018)
- Replicated: OpenVINS (ROS 2 code, rpng/open_vins)
- Student: Hemen Solomon  UGR/1728/16
- Part 5 partner: Nanat Abeshu  UGR/6300/16
- All clock times below are WSL local time (UTC+3), taken from file times (ls) or computed from the ROS clock printed in the run logs.

## 1. Summary

- OpenVINS built and ran in ROS 2 Humble on EuRoC Vicon Room 1 sequences (V1_01_easy, V1_02_medium, V1_03_difficult).
- The default stereo configuration diverged on every sequence tried. Cause unknown.
- Mono mode (launch arguments max_cameras:=1 use_stereo:=false) gave one clean, evaluable result on V1_01_easy: APE RMSE 0.947 m (paper, mono SLAM: 0.058 m, ten-run mean).
- 12 of the 13 recorded estimate files contain a backward jump in time, so their evo numbers are not used as results. Cause unknown (Problem 5).
- The two papers share no sequence with reported numbers, so the sequence comes from the replicated paper (V1_01_easy, which is in OpenVINS Table II).
- Error over time on the valid run: RMSE 0.472 m (first 100 s), 0.372 m (100 to 115 s), 2.043 m (115 to 140 s); maximum 2.453 m at 124.8 s. The final 25 s hold most of the squared error, but even the earlier part is about eight times the paper's 0.058 m.
- Deliverables: screen recording (RViz run), repository https://github.com/hemen-30/odometry-openvins-euroc, report PDF.

## 2. Timeline

| Date and time | What |
|---|---|
| 2026-12-21 20:01 | evo virtual environment created |
| 2026-12-21 20:09 to 20:27 | open_vins cloned (20:09), build folder 20:18, install folder 20:27 (18 min 43 s build) |
| 2026-12-24 07:58 | vicon_room1.zip copied into Ubuntu |
| 2026-12-24 08:07 | rosbags virtual environment created |
| 2026-12-24 08:08 / 08:09 | V1_03_difficult converted / ground truth unzipped |
| 2026-12-24 08:10 | Run 1 (V1_03, stereo, RViz); recording folder 08:15 |
| 2026-12-24 08:52 | Run 2 (V1_03, stereo, half speed) finished |
| 2026-12-24 08:58 / 08:59 | V1_01_easy converted / ground truth unzipped |
| 2026-12-24 09:06 | Run 3 (V1_01, stereo) finished; log 09:05 |
| 2026-12-24 09:18 | Run 4 (V1_01, mono) finished |
| 2026-12-26 09:38 | Run 5 (V1_03, mono) finished |
| 2026-12-26 09:43 / 09:45 | V1_02_medium converted / ground truth unzipped |
| 2026-12-26 09:50 | Run 6 (V1_02, mono) finished |
| 2026-12-26 10:08 | Run 7 (V1_02, mono, RViz) finished |
| 2026-12-26 10:14 | Run 8 (V1_02, mono, clean start) playback started; recording folder 10:18 |
| 2026-12-26 15:16 | first run of the evaluation script on v101_mono |
| 2026-12-26 15:46, 15:49, 15:52 | Runs v101_b, v101_c, v101_d (playback start, from the ROS clock) |
| 2026-12-26 16:06, 16:10 | Runs v101_e, v101_f (isolated ROS domain; playback start, from the ROS clock) |
| 2026-12-27 08:04 / 08:05 | screen recording (Robotics_assignment_demo.mp4) and screenshot (Robotics.png) copied into ~/results/rviz (these are file copy times; the recording itself was made before that) |

## 3. Experimental setup

### Hardware
- CPU: Intel Core i5-13500H, 16 threads
- RAM: 16 GB laptop total; 7.6 GiB visible inside WSL2 (2.0 GiB swap)
- GPU: intel(R) Iris(R) Xe Graphics; not used (OpenVINS needs no GPU)
- Disk: 1007 GB WSL disk, 950 GB free at the start

### Software
- OS: Windows 11 version 26H2, Ubuntu 22.04.5 LTS on WSL2
- ROS 2: Humble
- Code: github.com/rpng/open_vins, commit 69488123ed9362dd44b6f28e7f4680abbff1442b, latest commit date 30 Nov 2025 (Sun Nov 30 00:23:17 2025 -0800)
- Already installed: git 2.34.1, colcon, rviz2, cv_bridge, image_transport, rosbag2_storage_default_plugins, unzip 6.0, libboost-all-dev 1.74.0.3, libeigen3-dev 3.4.0
- Installed by me: libceres-dev (apt), python3-venv, evo (~/evo_venv; version: Version: 1.38.0 ), rosbags 0.11.11 (~/rosbags_venv)
- Build: ~/ov_ws, colcon, Release, MAKEFLAGS=-j2, sequential executor; 5 packages finished in 18 min 43 s (ov_msckf 8 min 27 s); ov_core, ov_eval, ov_init and ov_msckf printed warnings on stderr, no failures
- RViz opens and works (it prints "Stereo is NOT SUPPORTED", harmless)

### Configuration
- Config: euroc_mav (installed copy ~/ov_ws/install/ov_msckf/share/ov_msckf/config/euroc_mav/estimator_config.yaml)
- Values checked: use_stereo true, max_cameras 2, calib_cam_timeoffset true, max_slam 50, max_slam_in_update 25, max_msckf_in_update 40, gravity_mag 9.81, init_imu_thresh 1.5, init_dyn_use false, use_klt true, num_pts 200, downsample_cameras false
- Parameters changed from default: none for the stereo runs; for the mono runs only the two launch arguments max_cameras:=1 and use_stereo:=false (no file edited)

### Procedure
1. Replay the sequence: `ros2 bag play ~/datasets/SEQUENCE --topics /cam0/image_raw /imu0` (mono; stereo runs also play /cam1/image_raw).
2. Run OpenVINS: `ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav max_cameras:=1 use_stereo:=false` (mono).
3. Record the estimate: `ros2 bag record /ov_msckf/poseimu -o ~/runs/TAG`.
4. Convert and check: `evo_traj bag2 ~/runs/TAG /ov_msckf/poseimu --save_as_tum`, then ~/check_tum.py counts timestamp steps that do not increase.
5. Evaluate: `evo_ape tum data.tum ov_msckf_poseimu.tum --align --verbose` and `evo_rpe ... --align --delta N --delta_unit m` (reference first, estimate second; SE(3) Umeyama alignment, no scale correction).
6. Helper scripts: ~/run_one.sh SEQUENCE TAG (kills leftovers with pkill, starts OpenVINS, recorder and playback in one terminal, prints the number of OpenVINS instances), ~/check_tum.py, eval_run2.sh (conversion, integrity check, ATE, RPE at 2, 4 and 8 m, plots).

## 4. Dataset

- Source: EuRoC MAV, Vicon Room 1 ZIP (5762.35 MB), ETH Research Collection, via projects.asl.ethz.ch/datasets/euroc-mav (the OpenVINS download link was dead, see Problem 1).
- Contents: V1_01_easy, V1_02_medium, V1_03_difficult; each a ROS 1 .bag plus a .zip with the ground truth.
- Conversion: `rosbags-convert --src X.bag --dst ~/datasets/X --dst-version 8` (the tool OpenVINS's conversion guide recommends).

| Sequence | Converted bag | Ground truth used (TUM file) |
|---|---|---|
| V1_01_easy | IMU 29,120 msgs; cam0 and cam1 2,912 frames each | 28,712 poses, 58.592 m path, 143.555 s |
| V1_02_medium | cam0 1,710 frames; imu0 17,100 msgs | 16,702 poses, 75.891 m path, 83.505 s |
| V1_03_difficult | 1.5 GiB, 109.896 s, 79,588 msgs (imu0 21,500; cam0 and cam1 2,149 each) | 20,932 poses, 78.982 m path, 104.655 s |

- Data check, V1_01_easy bag: IMU dt exactly 0.005 s, camera dt 0.05 s, no non-increasing timestamps, mean accelerometer norm of the first 200 IMU messages 9.838 m/s², images 752x480 mono8, cam0 and cam1 stamps identical.
- Data check, V1_02_medium bag: header stamps and bag times have no backward steps (max |header - bag time| 0.069 s for cam0, 0.071 s for imu0).
- The OpenVINS paper recalculated the V1_01_easy ground truth because the original has incorrect orientation. I used the original file.

## 5. Results

### 5.1 Valid result: V1_01_easy, mono (run v101_mono, 2026-12-24 09:18)
- Recorded file: 2800 poshttps://youtu.be/NLX_TVWwkRQ?si=LDVcNrySFDE4OgZ1es, 139.952 s, estimated path 64.645 m vs ground truth 58.592 m, 0 backward steps.
- APE translation (2781 pairs): RMSE 0.947 m, mean 0.700, median 0.474, std 0.638, min 0.106, max 2.453.
- RPE translation: 2 m segments (31 pairs) RMSE 0.411, mean 0.325, max 1.076; 4 m (16 pairs) RMSE 0.586, mean 0.469, max 1.568; 8 m (8 pairs) RMSE 0.943, mean 0.755, max 2.018.
- Files: ~/results/v101_mono (ape.pdf, traj_xy.pdf, ape.txt, rpe_*.txt).
- Visualisation in RViz (Part 3.2): Robotics_assignment_demo.
- In the stereo logs the update time was about 4 to 27 ms, with 0.5 to 7.5 ms of lag.

### 5.1b Verification and deliverables for Part 3
- Independent cross-check: my own numpy implementation (nearest timestamp within 0.01 s, SE(3) Umeyama alignment) reproduced evo exactly: 2781 matched pairs, RMSE 0.947, mean 0.700, median 0.474, max 2.453 m; path length 64.645 m (estimate) and 58.592 m (ground truth).
- Error over time (same alignment, fitted once to the whole trajectory): t < 100 s RMSE 0.472 m; 100 to 115 s 0.372 m; 115 to 140 s 2.043 m; maximum 2.453 m at 124.8 s of 140 s.
- Plots inspected: ape.pdf (APE over time and trajectory coloured by error) and traj_xy.pdf (x-y view, x/y/z over time, roll/pitch/yaw, speed).
- RViz screen recording (Part 3.2): Robotics_assignment_demo.mp4, 440 MB, uploaded to YouTube: [https://youtu.be/NLX_TVWwkRQ?si=LDVcNrySFDE4OgZ1]. Screenshot Robotics.png is in the repository as figures/rviz_screenshot.png.
- Repository: https://github.com/hemen-30/odometry-openvins-euroc (README, config, scripts, results, these notes as docs/lab_notes.md).

### 5.2 Paper values for comparison (OpenVINS Table II, ten-run mean ATE, degrees / metres)

| | V1_01 | V1_02 | V1_03 | V2_01 | V2_02 | Average |
|---|---|---|---|---|---|---|
| mono OpenVINS SLAM | 0.699 / 0.058 | 1.675 / 0.076 | 2.542 / 0.063 | 0.773 / 0.124 | 1.538 / 0.074 | 1.445 / 0.079 |
| mono OpenVINS VIO | 0.642 / 0.076 | 1.766 / 0.096 | 2.391 / 0.344 | 1.164 / 0.121 | 1.248 / 0.106 | 1.442 / 0.148 |
| stereo OpenVINS SLAM | 0.856 / 0.061 | 1.813 / 0.047 | 2.764 / 0.059 | 1.037 / 0.056 | 1.292 / 0.047 | 1.552 / 0.054 |
| mono VINS-Fusion VIO | 1.199 / 0.064 | 3.542 / 0.103 | 5.934 / 0.202 | 1.585 / 0.073 | 2.370 / 0.079 | 2.926 / 0.104 |

- Table III (RPE, averaged over all sequences), mono OpenVINS SLAM: 0.661 / 0.074 at 8 m up to 1.289 / 0.122 at 48 m.
- The authors ran each algorithm ten times and report the mean.

### 5.3 Comparison with the paper (Part 3.4)
- Paper (Table II, mono SLAM, V1_01, ten-run mean): 0.058 m. Mine: 0.947 m, about 16 times larger, from one valid run.
- Error over time: RMSE 0.472 m for t < 100 s, 0.372 m for 100 to 115 s, 2.043 m for 115 to 140 s; median 0.474 m; maximum 2.453 m at 124.8 s. Even the first 115 s are about eight times the paper's value, so late drift explains why my RMSE is large but not the whole gap. The alignment was fitted once to the whole trajectory, which influences the per-segment numbers (untested).
- Plots: x, y and z follow the ground truth for about the first 115 s; at the end x is off by about 0.9 m, y by about 2 m, and z is about 0.3 m against 0.95 m. Yaw is offset by roughly 10 to 30 degrees throughout (the original ground-truth orientation is known to be wrong). The roll curve jumping between +180 and -180 degrees is angle wraparound, not an error.
- Estimated path length 64.645 m against 58.592 m ground truth (about 10% longer). The OpenVINS docs show an example evaluation on V1_01_easy with 2813 poses and a path length of 57.36 m; the configuration and version of that example are unknown.
- RPE: 8 m segments RMSE 0.943 m (only 8 segments) against 0.074 m in Table III (mono SLAM, averaged over all sequences), so not a like-for-like comparison.
- Possible reasons, none tested: (1) one run against a ten-run mean (my valid run was the only one of six V1_01 mono attempts that passed the timestamp check); (2) evaluation method: the OpenVINS docs examples use posyaw alignment, evo used full SE(3), which is more flexible, so alignment alone is unlikely to explain a larger error; (3) ground-truth orientation problem (affects rotation, translation unlikely); (4) code version (paper 2020, code 2025-11-30); (5) ROS version and environment (the paper names only a Xeon E3-1505M v6 for its runtime test); (6) recording problems (12 of 13 files with timestamp jumps).

### 5.4 All recorded runs

| Run / tag | Sequence, mode | Poses | Path length (m) | Backward steps | Outcome |
|---|---|---|---|---|---|
| 1 / v103_run1 | V1_03, stereo, RViz | 2005 | 24,501.698 | 1 | diverged (APE RMSE 2363.227 m, not reliable) |
| 2 / v103_run2 | V1_03, stereo, half speed, no RViz | 2005 | 36,753.706 | 32 | diverged (229.168 m, not reliable) |
| 3 / v101_run1 | V1_01, stereo | 2800 | 7,199.544 | 1 | diverged (777.139 m, not reliable) |
| 4 / v101_mono | V1_01, mono | 2800 | 64.645 | 0 | **valid**, 0.947 m |
| 5 / v103_mono | V1_03, mono, RViz | 1986 | 15,301.686 | 1 | diverged (OpenVINS log: distance travelled 11,113.56 m; APE 4018.738 m, not reliable) |
| 6 / v102_mono | V1_02, mono | 1610 | 92.278 | 1 (-78.703 s at index 460) | file invalid (APE 0.344 m, not reliable) |
| 7 / v102_mono_final | V1_02, mono, RViz | 1610 | 80.054 | 1 (-80.457 s at index 57) | file invalid (APE 0.548 m, not reliable) |
| 8 / v102_a | V1_02, mono, clean start | 1610 | not recorded | 1 (560.115 s to 530.067 s at index 599) | file invalid; OpenVINS log distance travelled 347.11 m for a 75.9 m flight |
| 9 / v101_b | V1_01, mono | 2780 | not recorded | 3 | file invalid, not evaluated |
| 10 / v101_c | V1_01, mono | 2800 | not recorded | 1 | file invalid, not evaluated |
| 11 / v101_d | V1_01, mono | 2761 | not recorded | 1 | file invalid, not evaluated |
| 12 / v101_e | V1_01, mono, isolated ROS domain | 2800 | not recorded | 9 | file invalid, not evaluated |
| 13 / v101_f | V1_01, mono, isolated ROS domain | 2757 | not recorded | 1 | file invalid, not evaluated |
| 14 / v101_rviz | V1_01, mono, with RViz, for the screen recording | not recorded | not recorded | not checked | recorded for the visualisation only, not evaluated |

- Index-based statistics (number of poses, path length) are not affected by the timestamp problem; evo's matching against the ground truth is, so APE and RPE values from files with backward steps are not used as results.
- Commands for each run: the three-terminal procedure of section 3 (runs 1 and 2 stereo with /cam1/image_raw as well; run 2 with `-r 0.5`).

## 6. Problems encountered

### Problem 1: OpenVINS ROS 2 bag download link dead
- Symptom: the link for the V1_01_easy ROS 2 bag said the file does not exist.
- Diagnosis: dead link on the tutorial page; OpenVINS GitHub issue #547 (July 2026) is titled "EuRoC dataset links are broken" (older issue #449 reported the same).
- Fix: downloaded the original EuRoC data from the ETH Research Collection and converted the ROS 1 bags myself.

### Problem 2: ros2 bag info failed on the converted bag
- Symptom: `Exception on parsing info file: yaml-cpp: error at line 25, column 29: bad conversion`.
- Diagnosis: rosbags-convert wrote metadata in its default format version 9, which Humble could not parse (confirmed by the fix).
- Attempts and fix: `--dst-version 5` was refused ("expected 8 or 9"); `--dst-version 8` worked.

### Problem 3: TF_OLD_DATA warnings (Run 1) - unsolved
- Symptom: repeated "TF_OLD_DATA ignoring data from the past for frame cam0 / imu / cam1".
- Hypothesis: two programs publishing the same frames. My first check used pgrep -a ov_msckf, which cannot find the process (its name is run_subscribe_msckf), so it proved nothing. Later runs through run_one.sh (pkill, pgrep -af run_subscribe_msckf) always showed one OpenVINS instance. The warnings were not re-checked.
- Effect: the run continued normally.

### Problem 4: stereo estimate diverges (default euroc_mav) - cause unknown
- Symptom: OpenVINS's own log shows distance travelled in the thousands of metres for flights of 59 to 79 m (2619.82 m in the V1_01 stereo run, 873.90 m in Run 2). The "dist" value is distance travelled, not distance from the start.
- Ruled out: computer too slow (half speed without RViz still diverged; log shows about 65 Hz and 0.79 ms lag); sequence too hard (V1_01_easy diverged too); broken bag (data checks clean); changed settings (default config).
- Mono mode worked on V1_01_easy (Run 4).
- Related reports (not confirmed as my cause): OpenVINS issues #435, #350, #553.
- Not tried: check whether the divergence is reproducible with a clean stereo recording now that run_one.sh exists.

### Problem 5: recorded estimates contain a backward jump in time - cause unknown
- Symptom: evo_traj reported "2.1 s duration" for 1610 poses and a plotting error "bad timestamps". ~/check_tum.py counts steps where the timestamp does not increase: 12 of 13 files have at least one (table in 5.4); only v101_mono has none.
- Consequence: evo says "timestamps are sorted" but they are not, so its matching is unreliable and the numbers from those files are not used.
- Investigated and ruled out:
  - leftover OpenVINS process: run_one.sh kills leftovers, printed "none (good)" and "OpenVINS instances running: 1"; the jumps remained;
  - input data: bag header stamps and bag times have no backward steps;
  - OpenVINS restarting: each invalid run (v101_b to v101_f) logs exactly one "successful initialization";
  - other ROS 2 programs on the network: with nothing of mine running, `ros2 node list` and `ros2 topic list` showed only /parameter_events and /rosout; WSL uses NAT (172.31.x.x), no .wslconfig; reruns with ROS_DOMAIN_ID=87 and ROS_LOCALHOST_ONLY=1 still failed (v101_e: 9 backward steps, v101_f: 1). The settings were removed afterwards.
- What the recordings show (v101_b, 2780 messages): the recorder received them in correct order (0 receive-time backward steps), but the pose header stamps jump back 3 times. Near 60 s, two groups of poses are interleaved with header stamps about 0.3 s apart and positions about 0.1 m apart. After 135.10 s there is a gap of about 14.8 s in receive time, then poses stamped from about -0.15 s (relative) at position (0.10, 0.03, 0.14), near the start. For v102_a the OpenVINS log is smooth at the matching place (distance travelled 56.6 to 58.1 m).
- Not tried: OpenVINS's own state file (save_total_state true, written to /tmp/ov_estimate.txt, columns "timestamp q p v bg ba ..."; the launch file accepts config_path for a modified copy of the config); recording with another storage backend.

### Problem 6: evaluation script problems
- Symptom: the first evaluation script printed nothing for minutes, then an empty summary.
- Diagnosis: the RPE option --all_pairs is slow on 2800 poses; evo waited for an answer to "ape.pdf exists, overwrite?"; evo separates names and numbers with a tab, which my summary patterns did not match.
- Fix: eval_run2.sh removes old plots first, gives each evo command a 3-minute timeout, uses a non-window plotting backend, matches any whitespace, and computes RPE at 2, 4 and 8 m without --all_pairs.

### Problem 7: RViz empty after the ROS domain test
- Symptom: RViz showed nothing during a run.
- Cause: run_one.sh ran OpenVINS in ROS_DOMAIN_ID=87 while RViz used the default domain. Fix: removed the two settings from run_one.sh.


## 7. Reproducing the valid run

1. Install ROS 2 Humble, build OpenVINS at the commit above, install evo and rosbags.
2. Download the EuRoC Vicon Room 1 ZIP from the ETH Research Collection, convert V1_01_easy.bag with `rosbags-convert --dst-version 8`, unzip the ground truth, convert it to TUM with `evo_traj euroc ... --save_as_tum`.
3. Run section 3 (mono launch arguments). Check that ~/check_tum.py reports 0 backward steps. Note that in my setup most runs fail this check, so several attempts may be needed.
4. Evaluate with evo_ape and evo_rpe as in section 3.
