import numpy as np, sys
for f in sys.argv[1:]:
    e = np.loadtxt(f); t = e[:,0]; dt = np.diff(t)
    bad = np.where(dt <= 0)[0]
    print(f"{f}: {len(t)} poses, span {t[-1]-t[0]:.1f} s, backward steps: {len(bad)}")
