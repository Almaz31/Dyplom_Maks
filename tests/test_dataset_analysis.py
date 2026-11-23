from datetime import date, timedelta

import pytest

from tests.test_api import client, preview


def import_custom(offset=0):
    # Deliberately different column names and provenance from built-in sources.
    lines = ['observation_day;area_name;station_value']
    day = date(2010, 1, 1)
    while day < date(2016, 1, 1):
        value = offset+5+.2*(day.year-2010)+.1*day.month
        lines.append(f'{day};UA-46;{value}')
        day += timedelta(days=1)
    uploaded = preview('\n'.join(lines))
    result = client.post('/api/uploads/'+uploaded['token']+'/commit', json={
        'name': f'Independent station {offset}', 'source': 'User station CSV',
        'mapping': dict(date='observation_day', region='area_name', temperature='station_value'),
    })
    assert result.status_code == 200, result.text
    return 'dataset:'+result.json()['id']


def test_default_analysis_uses_local_era5_without_network(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError('Default analysis must use the prepared local dataset')
    monkeypatch.setattr('backend.time_series.urllib.request.urlopen', fail)
    result = client.post('/api/analytics/report', json={})
    assert result.status_code == 200
    body = result.json()
    assert body['filters']['source'] == 'era5'
    assert body['meta']['source'] == 'ECMWF ERA5 / Open-Meteo'
    assert body['quality']['complete'] == 312


def test_uploaded_dataset_drives_statistics_decomposition_arima_and_exports(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError('An imported dataset must not be replaced by remote ERA5')
    monkeypatch.setattr('backend.time_series.urllib.request.urlopen', fail)
    sources = [import_custom(), import_custom(30)]
    outputs = []
    for source in sources:
        selection = dict(source=source, location='UA-46', start='2010-01', end='2015-12',
                         metric='temperature', variables=['temperature'])
        report = client.post('/api/analytics/report', json=selection)
        assert report.status_code == 200, report.text
        body = report.json()
        assert body['meta']['source'] == 'User station CSV'
        assert body['quality']['complete'] == 72
        assert body['descriptions']['temperature']['count'] == 72
        assert set(body['descriptions']) == {'temperature'}
        decomposition = client.post('/api/analytics/decomposition', json=selection)
        assert decomposition.status_code == 200, decomposition.text
        d = decomposition.json()
        assert d['complete'] == 72 and d['total'] == 72
        assert d['per_decade'] == pytest.approx(2.)
        assert d['meta']['source'] == 'User station CSV'
        forecast = client.post('/api/analytics/forecast', json={**selection, 'horizon': 6})
        assert forecast.status_code == 200, forecast.text
        f = forecast.json()
        assert f['method'] == 'arima' and f['training_end'] == '2013-12'
        assert f['accuracy']['n'] == 24
        csv = client.post('/api/analytics/export/csv?view=forecast', json=selection)
        assert csv.status_code == 200 and 'User station CSV' in csv.content.decode('utf-8-sig')
        outputs.append((body, d, f))
    assert outputs[1][0]['stats']['mean']-outputs[0][0]['stats']['mean'] == pytest.approx(30.)
    for a, b in zip(outputs[0][1]['rows'], outputs[1][1]['rows']):
        assert b['value']-a['value'] == pytest.approx(30.)
    for a, b in zip(outputs[0][2]['future'], outputs[1][2]['future']):
        assert b['predicted']-a['predicted'] == pytest.approx(30.)
