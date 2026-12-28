"""Loop result for the handheld walk. Usage: python eval_walk.py walk1.tum"""
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

d = np.loadtxt(sys.argv[1])
print('backward timestamp steps:', int((np.diff(d[:, 0]) <= 0).sum()))
_, k = np.unique(d[:, 0], return_index=True)   # sort poses by timestamp
p = d[k, 1:4]
length = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
gap = np.linalg.norm(p[-1] - p[0])
print('poses %d, path %.2f m' % (len(p), length))
print('end-point error %.3f m (%.2f %% of path)' % (gap, 100 * gap / length))

plt.plot(p[:, 0], p[:, 1])
plt.plot(*p[0, :2], 'go', label='first pose')
plt.plot(*p[-1, :2], 'rx', label='last pose')
plt.axis('equal'); plt.grid(); plt.legend(); plt.xlabel('x (m)'); plt.ylabel('y (m)')
plt.savefig(sys.argv[1].rsplit('.', 1)[0] + '_path.png', dpi=200)
