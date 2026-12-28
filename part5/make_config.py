import os, re, shutil
src = os.path.expanduser('~/ov_ws/src/open_vins/config/euroc_mav/')
dst = os.path.expanduser('~/part5/config/')
os.makedirs(dst, exist_ok=True)

def edit(name, values):
    text = open(src + name).read()
    for key, val in values.items():
        text, n = re.subn(rf'^(\s*{key}:)[^#\n]*', rf'\g<1> {val} ', text, flags=re.M)
        print(name, key, '->', val, '' if n else '  NOT FOUND')
    open(dst + name, 'w').write(text)

edit('estimator_config.yaml', {'use_stereo': 'false', 'max_cameras': '1',
     'init_window_time': '2.0', 'init_imu_thresh': '0.2'})
edit('kalibr_imu_chain.yaml', {'accelerometer_noise_density': '1.0e-2',
     'accelerometer_random_walk': '1.0e-3', 'gyroscope_noise_density': '1.0e-3',
     'gyroscope_random_walk': '1.0e-4', 'rostopic': '/imu0', 'update_rate': '100.0'})

open(dst + 'kalibr_imucam_chain.yaml', 'w').write('''%YAML:1.0

cam0:
  T_imu_cam:
    - [0.0, -1.0, 0.0, 0.0]
    - [-1.0, 0.0, 0.0, 0.0]
    - [0.0, 0.0, -1.0, 0.0]
    - [0.0, 0.0, 0.0, 1.0]
  cam_overlaps: []
  camera_model: pinhole
  distortion_coeffs: [0.0, 0.0, 0.0, 0.0]
  distortion_model: radtan
  intrinsics: [507.5, 507.5, 323.0, 238.5]
  resolution: [640, 480]
  rostopic: /cam0/image_raw
  timeshift_cam_imu: 0.0
''')
