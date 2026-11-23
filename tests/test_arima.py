import numpy as np
import pytest

from backend.arima import cube_forecast, forecast
from backend.analytics_stats import forecast as monthly_forecast
from tests.test_analytics import monthly
from tests.test_api import client


def test_arima_recursion_matches_known_differenced_ar_process():
    delta = [2.]
    for _ in range(29):
        delta.append(.3+.6*delta[-1])
    y = np.r_[10., 10+np.cumsum(delta)]
    expected = []
    last, change = y[-1], delta[-1]
    for _ in range(5):
        change = .3+.6*change
        last += change
        expected.append(last)
    np.testing.assert_allclose(forecast(y, 5), expected, atol=1e-10)
    np.testing.assert_allclose(forecast(np.stack([y, y+20]), 5), [expected, np.asarray(expected)+20])


def test_arima_grid_training_cannot_see_years_after_origin():
    cube = np.random.default_rng(3).normal(size=(2, 38, 12, 4))
    changed = cube.copy(); changed[:, 20:] = 1e6
    np.testing.assert_array_equal(cube_forecast(cube, 19, 12), cube_forecast(changed, 19, 12))
    assert cube_forecast(cube, 19, 12).shape == (2, 12, 12, 4)
    for invalid in ([1, 2, 3], [1, 2, np.nan, 4]):
        with pytest.raises(ValueError):
            forecast(invalid, 2)


def test_annual_arima_rejects_gaps_in_calendar():
    from backend.prediction import forecast_metric
    rows = [{'year': y, 'temperature': 10.} for y in range(1981, 2019) if y != 2000]
    with pytest.raises(ValueError, match='неперервного'):
        forecast_metric(rows, 'temperature')


def test_arima_monthly_validation_and_bands_ignore_test_observations():
    rows = monthly(years=30)
    result = monthly_forecast(rows, 'temperature')
    changed = [{**r, 'temperature': r['temperature']+1000 if r['date'] >= result['test_start'] else r['temperature']} for r in rows]
    after = monthly_forecast(changed, 'temperature')
    assert result['method'] == 'arima'
    assert [r['predicted'] for r in result['validation']] == [r['predicted'] for r in after['validation']]
    np.testing.assert_allclose([r['high']-r['predicted'] for r in result['future']],
                               [r['high']-r['predicted'] for r in after['future']], atol=1e-10)


def test_default_and_explicit_arima_endpoints_agree_and_export_model():
    config = dict(year=2026, month=7, compact=True)
    default = client.post('/api/world/prediction', json=config)
    explicit = client.post('/api/world/prediction', json={**config, 'method': 'arima'})
    assert default.status_code == explicit.status_code == 200
    assert default.json() == explicit.json()
    assert default.json()['training']['order'] == [1, 1, 0]
    assert default.json()['training']['estimator'] == 'constrained conditional least squares'
    assert all(m['model'] == 'arima' for m in default.json()['regional'].values())
    selection = dict(source='nasa', location='country:UKR', start='2000-01', end='2025-12')
    result = client.post('/api/analytics/forecast', json=selection)
    assert result.status_code == 200
    assert result.json()['method'] == 'arima'
    csv = client.post('/api/analytics/export/csv?view=forecast', json=selection)
    assert csv.status_code == 200 and 'arima' in csv.content.decode('utf-8-sig')
