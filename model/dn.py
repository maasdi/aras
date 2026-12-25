import sys,numpy as np
from pyoidn.denoise import denoise as _d
def denoise(a):return np.asarray(_d(np.ascontiguousarray(a.astype(np.float32)),hdr=True))
