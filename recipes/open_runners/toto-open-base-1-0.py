"""DRAFT · Datadog toto 1.0 · Run with a trusted local Datadog/Toto-Open-Base-1.0 snapshot.
python toto-open-base-1-0.py /path/to/0411ceb27bdf7fc3e4892e99edc8ad08192dc3c5 history.npy 24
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
if root.name != "0411ceb27bdf7fc3e4892e99edc8ad08192dc3c5" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

from toto.data.util.dataset import MaskedTimeseries
from toto.inference.forecaster import TotoForecaster
from toto.model.toto import Toto
z = torch.tensor(x)
model = Toto.from_pretrained(str(root)).eval()
inputs = MaskedTimeseries(series=z, padding_mask=torch.ones_like(z,dtype=torch.bool),
    id_mask=torch.zeros_like(z), timestamp_seconds=torch.zeros_like(z),
    time_interval_seconds=torch.full((len(x),), 3600))
fc = TotoForecaster(model.model).forecast(inputs, prediction_length=h,
    num_samples=128, samples_per_batch=32)
out = [fc.quantile(q).detach().cpu().numpy().reshape(len(x),h) for q in levels]

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
