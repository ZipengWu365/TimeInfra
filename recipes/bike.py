"""Python 3.11 · python bike.py bike.zip. Use the original hourly UCI archive."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from statsforecast.models import SeasonalNaive

archive = Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"
with ZipFile(archive) as z:
    df = pd.read_csv(z.open("hour.csv"))
# The contemporaneous parts would leak the target. Only the target history is used.
assert (df.casual + df.registered == df.cnt).all()
clock = pd.to_datetime(df.dteday) + pd.to_timedelta(df.hr, unit="h")
series = pd.Series(df.cnt.to_numpy(float), index=clock).sort_index()
assert series.index.is_unique
rows = []
for origin in pd.date_range(start="2012-12-08", periods=7, freq="D"):
    past = series.reindex(pd.date_range(end=origin-pd.Timedelta(hours=1), periods=168, freq="h"))
    future = series.reindex(pd.date_range(origin, periods=24, freq="h"))
    if past.isna().any() or future.isna().any():
        raise ValueError("Missing clock hours. Do not compress time or skip a failed task.")
    assert past.index.max() < origin
    np.save(f"history-{origin.date()}.npy", past.to_numpy(dtype=np.float32)[None, :], allow_pickle=False)
    pred = SeasonalNaive(season_length=168).forecast(y=past.to_numpy(), h=24)["mean"]
    assert np.isfinite(pred).all() and pred.shape == (24,)
    for step, (obs, estimate) in enumerate(zip(future, pred), 1):
        rows.append([origin, step, obs, estimate, abs(obs-estimate)])
out = pd.DataFrame(rows, columns=["origin","step","actual","forecast","absolute_error"])
out.to_csv("bike_steps.csv", index=False)
print(json.dumps({"origins":7,"coverage":len(rows),"expected":168,"hourly_mae":round(out.absolute_error.mean(),6)}))

