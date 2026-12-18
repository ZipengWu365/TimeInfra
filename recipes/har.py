"""Python 3.11 · python har.py har.zip [--full]. Supply the official UCI archive."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from aeon.classification.convolution_based import RocketClassifier
from tslearn.neighbors import KNeighborsTimeSeriesClassifier
from sklearn.metrics import f1_score

parser = argparse.ArgumentParser()
parser.add_argument("archive", type=Path)
parser.add_argument("--full", action="store_true", help="Use all windows (expensive DTW search)")
args = parser.parse_args()
assert hashlib.sha256(args.archive.read_bytes()).hexdigest() == "c00b803081a5c797cd5e4b83700a9810b38d53d9d84e01917e090e1fdbc81031"
outer = zipfile.ZipFile(args.archive)
source = zipfile.ZipFile(io.BytesIO(outer.read("UCI HAR Dataset.zip")))


def load(split):
    prefix = "UCI HAR Dataset/" + split + "/"
    def values(key):
        with source.open(prefix + key + "_" + split + ".txt") as f:
            return np.loadtxt(f)
    subjects = values("subject").astype(int)
    y = values("y").astype(int)
    # Fixed small fixture, stratified for execution checks only.
    keep = np.arange(len(y)) if args.full else np.concatenate(
        [np.flatnonzero(y == k)[:4] for k in range(1, 7)])
    x = np.stack([values("Inertial Signals/body_acc_" + axis)[keep] for axis in "xyz"], axis=1)
    return x, y[keep], set(subjects)


x, y, train_ids = load("train")
test, labels, test_ids = load("test")
if train_ids & test_ids:
    raise ValueError("Participant overlap between train and test sets")
mu, sd = x.mean((0, 2), keepdims=True), x.std((0, 2), keepdims=True)
x, test = [(a - mu) / np.maximum(sd, 1e-8) for a in (x, test)]
xt, zt = [np.swapaxes(a, 1, 2) for a in (x, test)]
np.testing.assert_equal(xt.swapaxes(1, 2), x)
assert np.shares_memory(x, xt)
rocket = RocketClassifier(n_kernels=128 if not args.full else 10000, random_state=7, n_jobs=1)
dtw = KNeighborsTimeSeriesClassifier(n_neighbors=1, metric="dtw", n_jobs=1)
predictions = {"rocket": rocket.fit(x, y).predict(test), "dtw": dtw.fit(xt, y).predict(zt)}
result = {"shared_subjects": 0, "train_shape": list(x.shape), "test_shape": list(test.shape)}
for name, pred in predictions.items():
    assert pred.shape == labels.shape and np.isfinite(pred).all()
    result[name] = float(f1_score(labels, pred, average="macro", labels=range(1,7), zero_division=0)) if args.full else len(pred)
print(json.dumps(result))

