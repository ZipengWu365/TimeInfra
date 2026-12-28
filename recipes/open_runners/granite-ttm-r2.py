"""DRAFT · granite-tsfm · Run with a trusted local ibm-granite/granite-timeseries-ttm-r2 snapshot.
python granite-ttm-r2.py /path/to/d6a79570cac0f33d526601cd3a0fc7c80a8f9a2f history.npy 24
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
if root.name != "d6a79570cac0f33d526601cd3a0fc7c80a8f9a2f" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

from tsfm_public import TinyTimeMixerForPrediction
model = TinyTimeMixerForPrediction.from_pretrained(str(root)).eval()
if x.shape[1] != model.config.context_length:
    raise ValueError("Match the configured context before comparison")
with torch.no_grad():
    y = model(past_values=torch.tensor(x[:, :, None])).prediction_outputs
# A deterministic point is not an estimated median. No artificial quantile spread.
levels = ["point"]
out = y[:, :h, 0].cpu().numpy()[None, :, :]

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
