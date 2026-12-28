"""DRAFT · timesfm 2.5 PyTorch API · Run with a trusted local google/timesfm-2.5-200m-pytorch snapshot.
python timesfm-2-5-200m.py /path/to/1d952420fba87f3c6dee4f240de0f1a0fbc790e3 history.npy 24
Input float channels × time. Use an isolated environment with the official API.
"""
import os
import sys
import random
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import torch

random.seed(7)
torch.manual_seed(7)
np.random.seed(7)
root = Path(sys.argv[1])
if root.name != "1d952420fba87f3c6dee4f240de0f1a0fbc790e3" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

import timesfm
model = timesfm.TimesFM_2p5_200M_torch()
model.load_checkpoint(str(root), torch_compile=False)
model.compile(timesfm.ForecastConfig(max_context=2048, max_horizon=128, normalize_inputs=True))
if x.shape[1] > 2048:
    raise ValueError("Increase the compiled context for a matched comparison")
point, q = model.forecast(horizon=h, inputs=list(x))
# Index 0 is the mean. Indices 1 to 9 are deciles.
out = q[:, :, [1, 5, 9]].transpose(2, 0, 1)

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
