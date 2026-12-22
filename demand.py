"""One-day-ahead expanding-window replay. Supply a local CSV or fetch the original."""
import csv
import sys
from io import StringIO
from pathlib import Path
from urllib.request import urlopen
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

URL = "https://vincentarelbundock.github.io/Rdatasets/csv/fpp2/elecdaily.csv"


def design(rows):
    if [int(r["rownames"]) for r in rows] != list(range(1, 366)):
        raise ValueError("Expected 365 consecutive days in source order")
    y = np.array([float(r["Demand"]) for r in rows])
    work = np.array([int(r["WorkDay"]) for r in rows])
    if not np.isfinite(y).all() or min(y) <= 0 or not np.isin(work, [0, 1]).all():
        raise ValueError("Invalid daily record")
    x = np.array([[work[t], t % 7, y[t-1], y[t-7], y[t-14], y[t-7:t].mean()]
                  for t in range(14, len(y))])
    return x, y[14:]


def replay(rows):
    x, y = design(rows)
    history = [[], []]
    for i in range(90, len(y)):
        model = GradientBoostingRegressor(n_estimators=40, max_depth=2, random_state=42)
        model.fit(x[:i], y[:i])
        for track, pred in zip(history, [x[i, 3], model.predict(x[i:i+1])[0]]):
            errors = [item[0] for item in track[-60:]]
            radius = np.quantile(errors, .90, method="higher") if errors else np.nan
            error = abs(y[i] - pred)
            track.append((error, error <= radius, 2 * radius, y[i] - pred))
    for name, track in zip(["weekly", "boosted"], history):
        err, hit, width, short = np.array(track[60:]).T
        print(f"{name}: days={len(err)}, MAE={err.mean():.2f}, coverage={hit.mean():.1%}, "
              f"mean width={width.mean():.2f}, worst underforecast={short.max():.2f}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        data = Path(sys.argv[1]).read_text()
    else:
        with urlopen(URL, timeout=30) as response:
            data = response.read().decode()
    replay(list(csv.DictReader(StringIO(data))))
