"""DRAFT · tirex · Run with a trusted local NX-AI/TiRex snapshot.
python tirex.py /path/to/43ebaaff068c1390785c387b3e5178df3f4c92ca history.npy 24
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
if root.name != "43ebaaff068c1390785c387b3e5178df3f4c92ca" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

from tirex import load_model
model = load_model(str(root / "model.ckpt"), device="cpu")
q, _ = model.forecast(context=torch.tensor(x), prediction_length=h)
indices = [list(model.config.quantiles).index(v) for v in levels]
out = q[:, :, indices].detach().float().cpu().numpy().transpose(2, 0, 1)

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
