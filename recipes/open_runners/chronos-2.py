"""DRAFT · chronos-forecasting · Run with a trusted local amazon/chronos-2 snapshot.
python chronos-2.py /path/to/29ec3766d36d6f73f0696f85560a422f50e8498c history.npy 24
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
if root.name != "29ec3766d36d6f73f0696f85560a422f50e8498c" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

from chronos import BaseChronosPipeline
model = BaseChronosPipeline.from_pretrained(str(root), device_map="cpu")
rows = []
for series in x:
    q, _ = model.predict_quantiles(torch.tensor(series[None]), prediction_length=h, quantile_levels=levels)
    rows.append(q[0].detach().float().cpu().numpy().reshape(h, len(levels)))
out = np.stack(rows).transpose(2, 0, 1)

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
