"""Python 3.11 · python structure.py. Offline decomposition vs a one-sided filter."""
import json
import numpy as np
from statsmodels.tsa.seasonal import STL
import ruptures as rpt

rng = np.random.default_rng(7)
t = np.arange(384)
truth = [128, 256]
trend = np.where(t < 128, 0., np.where(t < 256, 4., -2.))
season = np.sin(2 * np.pi * t / 24)
y = trend + season + rng.normal(0, .05, len(t))
offline = STL(y, period=24).fit()
causal = lambda a: np.convolve(a, np.ones(24) / 24, mode="full")[:len(a)]
changed = y.copy()
changed[128:] += 8
np.testing.assert_allclose(causal(y)[:128], causal(changed)[:128])
assert not np.allclose(offline.trend[:128], STL(changed, period=24).fit().trend[:128])
events = rpt.Pelt(model="l2", min_size=24, jump=1).fit(y - offline.seasonal).predict(pen=15)[:-1]
remaining = set(truth)
for point in events:
    candidates = [p for p in remaining if abs(p - point) <= 4]
    if candidates:
        remaining.remove(min(candidates, key=lambda p: abs(p - point)))
tp = len(truth) - len(remaining)
print(json.dumps({"offline_trend_mae":round(float(abs(offline.trend-trend).mean()),6),
                  "causal_prefix_invariant":True,"event_tolerance":4,
                  "matched":tp,"predicted":len(events),"expected":len(truth),
                  "event_f1":2*tp/(len(events)+len(truth))}))

