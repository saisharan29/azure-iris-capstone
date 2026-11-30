"""Reproducible Iris training; the held-out test set never participates in fitting."""
import json
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.datasets import load_iris
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
VERSION = "1.0.0"


def train():
    data = load_iris()
    indices = np.arange(len(data.target))
    train_idx, test_idx = train_test_split(indices, test_size=0.2, stratify=data.target, random_state=42)
    x_train, x_test = data.data[train_idx], data.data[test_idx]
    y_train, y_test = data.target[train_idx], data.target[test_idx]
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
    baseline = DummyClassifier(strategy="most_frequent")
    metrics = {}
    for name, estimator in [("model", model), ("baseline", baseline)]:
        estimator.fit(x_train, y_train)
        pred = estimator.predict(x_test)
        metrics[name] = {"accuracy": accuracy_score(y_test, pred), "macro_f1": f1_score(y_test, pred, average="macro")}
    target = ROOT / f"model-{VERSION}.joblib"
    joblib.dump({"model": model, "classes": data.target_names.tolist(), "version": VERSION}, target)
    timings = []
    for _ in range(100):
        start = time.perf_counter()
        model.predict_proba(x_test[:1])
        timings.append((time.perf_counter() - start) * 1000)
    metrics.update({"seed": 42, "train_rows": len(train_idx), "test_rows": len(test_idx),
                    "test_indices": test_idx.tolist(), "model_version": VERSION,
                    "model_bytes": target.stat().st_size, "cpu_latency_p95_ms": float(np.percentile(timings, 95)),
                    "source": "https://archive.ics.uci.edu/dataset/53/iris", "license": "CC BY 4.0"})
    (ROOT / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    train()
