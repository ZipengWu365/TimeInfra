"""DRAFT · uni2ts and gluonts · Run with a trusted local Salesforce/moirai-2.0-R-small snapshot.
python moirai-2-0-small.py /path/to/30f43ff08c8494f4943ae1521e9d4e94a0fbb389 history.npy 24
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
if root.name != "30f43ff08c8494f4943ae1521e9d4e94a0fbb389" or not root.is_dir():
    raise ValueError("Provide the pinned snapshot directory. Verify its contents independently.")
x = np.load(sys.argv[2], allow_pickle=False).astype("float32")
h = int(sys.argv[3])
if x.ndim != 2 or not np.isfinite(x).all() or not 1 <= h <= 64:
    raise ValueError("Expected finite C x T history and 1 to 64 forecast steps")
levels = [0.1, 0.5, 0.9]

import pandas as pd
from gluonts.dataset.common import ListDataset
from uni2ts.model.moirai2 import Moirai2Forecast, Moirai2Module
model = Moirai2Forecast(module=Moirai2Module.from_pretrained(str(root)),
    prediction_length=h, context_length=x.shape[1], target_dim=1,
    feat_dynamic_real_dim=0, past_feat_dynamic_real_dim=0)
ds = ListDataset([dict(start=pd.Period("2012-01-01",freq="h"), target=row) for row in x], freq="h")
forecasts = list(model.create_predictor(batch_size=1).predict(ds))
out = [[pred.quantile(q) for pred in forecasts] for q in levels]

out = np.asarray(out, dtype=float)
if out.shape != (len(levels), len(x), h) or not np.isfinite(out).all():
    raise ValueError("Check the upstream output axes and requested horizon")
np.savez("forecast.npz", forecast=out, levels=levels)
print(out.shape)
