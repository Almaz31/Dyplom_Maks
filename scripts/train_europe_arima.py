"""Rebuild ARIMA predictions and chronological audits for both local snapshots."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.arima import LABEL, cube_forecast
from backend.europe_ml import load_snapshot, cube_from, features, physical, period

LABELS = {'mean': 'Сезонне середнє 10 років', 'trend': 'Сезонний тренд 20 років', 'arima': LABEL}


def build(cutoff):
    data = load_snapshot(cutoff)
    cube = cube_from(data)
    points = data['points']
    horizons = 2030-cutoff
    calibration = [2012, 2013, 2014] if cutoff == 2018 else [2019, 2020, 2021]
    evaluation = list(range(2015, 2019)) if cutoff == 2018 else list(range(2022, 2026))
    targets = calibration+evaluation
    names = list(LABELS)
    neighbours = []
    for p in points:
        distance = [(q['lat']-p['lat'])**2+((q['lon']-p['lon'])*np.cos(np.deg2rad(p['lat'])))**2 for q in points]
        neighbours.append(np.argsort(distance)[:20])
    origins = sorted({t-h for t in targets for h in range(1, horizons+1)} | {cutoff})
    # Each fold is fitted once, solely to years at or before its origin.
    fitted = {o: physical(cube_forecast(cube, o-1981, horizons)) for o in origins}
    values, widths, errors, scores = [], [], [], []
    for h in range(1, horizons+1):
        forecasts = {}
        for origin in origins:
            _, mean, trend = features(cube, points, origin-1981, h)
            forecasts[origin] = {'mean': physical(mean).reshape(len(points), 12, 4),
                                 'trend': physical(trend).reshape(len(points), 12, 4),
                                 'arima': fitted[origin][:, h-1]}
        for month in range(13):
            e = np.stack([np.stack([period(forecasts[t-h][kind], month, t)-period(cube[:, t-1981], month, t)
                                    for t in targets]) for kind in names]).astype(np.float32)
            value = period(forecasts[cutoff]['arima'], month, cutoff+h)
            radius = np.asarray([np.quantile(np.abs(e[2, :3, near, :]), .8, axis=(0, 1)) for near in neighbours])
            metrics = []
            for mi in range(4):
                candidates = []
                for ki, kind in enumerate(names):
                    test = e[ki, 3:, :, mi]
                    candidates.append(dict(model=kind, label=LABELS[kind], selection_mae=None,
                                           evaluation_mae=float(np.abs(test).mean()), rmse=float(np.sqrt((test**2).mean()))))
                metrics.append(dict(model='arima', model_label=LABEL, selection_mae=None, candidates=candidates))
            values.append(value); widths.append(radius); errors.append(e)
            scores.append(dict(horizon=h, month=month, metrics=metrics))
    out = ROOT/'samples/europe_models/arima'/str(cutoff)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out/'forecasts.npz', values=np.stack(values), widths=np.stack(widths), candidate_errors=np.stack(errors))
    report = dict(model='arima', order=[1, 1, 0], estimator='constrained conditional least squares',
                  phi_bounds=[-.98, .98], drift=True, model_names=names,
                  fingerprint=hashlib.sha256((ROOT/'samples/europe-weather-full.json.gz').read_bytes()).hexdigest(),
                  training_end=cutoff, train_rows=int(cube.size), boosting_rows=0, features=1,
                  selection_targets=[], calibration_targets=calibration, evaluation_targets=evaluation,
                  validation_targets=targets, scores=scores)
    if cutoff == 2025:
        report['observed_fingerprint'] = hashlib.sha256((ROOT/'samples/europe-weather-observed.json.gz').read_bytes()).hexdigest()
    (out/'report.json').write_text(json.dumps(report, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'ARIMA {cutoff}: {len(points)} points, {horizons} horizons, {len(targets)} validation years', flush=True)


if __name__ == '__main__':
    for cutoff in (2018, 2025):
        build(cutoff)
