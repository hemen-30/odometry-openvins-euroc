import cv2, numpy as np, rosbag2_py
from rclpy.serialization import serialize_message
from sensor_msgs.msg import Image, Imu

src = '0f8012d710/'
imu = np.genfromtxt(src + 'imu.csv', delimiter=',', skip_header=1)
cam_t = np.genfromtxt(src + 'odometry.csv', delimiter=',', skip_header=1, usecols=0)

w = rosbag2_py.SequentialWriter()
w.open(rosbag2_py.StorageOptions(uri='walk_bag', storage_id='sqlite3'),
       rosbag2_py.ConverterOptions('', ''))
for name, typ in (('/cam0/image_raw', 'sensor_msgs/msg/Image'), ('/imu0', 'sensor_msgs/msg/Imu')):
    w.create_topic(rosbag2_py.TopicMetadata(name=name, type=typ, serialization_format='cdr'))

def put(topic, msg, t, frame):
    ns = int(round(t * 1e9))
    msg.header.stamp.sec, msg.header.stamp.nanosec = divmod(ns, 1000000000)
    msg.header.frame_id = frame
    w.write(topic, serialize_message(msg), ns)

def put_imu(r):
    m = Imu()
    a, g = -9.80665 * r[1:4], r[4:7]
    m.linear_acceleration.x, m.linear_acceleration.y, m.linear_acceleration.z = map(float, a)
    m.angular_velocity.x, m.angular_velocity.y, m.angular_velocity.z = map(float, g)
    put('/imu0', m, r[0], 'imu')

video = cv2.VideoCapture(src + 'rgb.mp4')
i = k = n = 0
while True:
    ok, f = video.read()
    if not ok or i >= len(cam_t):
        break
    if i % 3 == 0:
        while k < len(imu) and imu[k, 0] <= cam_t[i]:
            put_imu(imu[k]); k += 1
        assert f.shape[:2] == (1440, 1920), f.shape
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (640, 480), interpolation=cv2.INTER_AREA)
        m = Image(height=480, width=640, encoding='mono8', step=640, data=g.tobytes())
        put('/cam0/image_raw', m, cam_t[i], 'cam0'); n += 1
    i += 1
for r in imu[k:]:
    put_imu(r)
print('images:', n, ' imu:', len(imu), ' video frames:', i)
