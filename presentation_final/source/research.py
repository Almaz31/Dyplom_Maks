"""Reproduce presentation evidence through the running, unchanged application."""
from pathlib import Path
import json, urllib.request, hashlib
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'presentation_final/source'
def call(path, payload=None):
    req=urllib.request.Request('http://127.0.0.1:8002/api/'+path, data=json.dumps(payload).encode() if payload else None, headers={'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(req,timeout=180))
def save(name,data): (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
sources=call('analytics/sources'); save('sources.json',sources)
rank=[]
for source in sources['sources'][:2]:
    for loc in source['locations']:
        if source['id']=='nasa' and not loc['id'].startswith('country:'): continue
        for metric in ['temperature','precipitation']:
            sel=dict(source=source['id'],location=loc['id'],metric=metric,start='2000-01',end='2025-12',baseline_start=1991,baseline_end=2020)
            r=call('analytics/report',sel)
            rows=[x for x in r['rows'] if x['anomaly'] is not None]
            for mode,key,rev in [('hot','anomaly',True),('cold','anomaly',False)] if metric=='temperature' else [('wet','precipitation_pct',True)]:
                best=sorted(rows,key=lambda x:x[key] if x[key] is not None else -1e9,reverse=rev)[:3]
                for row in best: rank.append(dict(source=source['id'],location=loc['id'],name=loc['name'],metric=metric,mode=mode,row=row,quality=r['quality'],baseline=r['baseline']))
save('candidate_scan.json',rank)
for name,sel in {'ukraine':dict(source='nasa',location='country:UKR',metric='temperature'), 'rain-ukraine':dict(source='nasa',location='country:UKR',metric='precipitation')}.items():
    save(name+'.json',call('analytics/report',{**sel,'start':'2000-01','end':'2025-12'}))
save('forecast.json',call('analytics/forecast',dict(source='nasa',location='country:UKR',start='2000-01',end='2025-12',metric='temperature',horizon=12,test_months=24,method='arima')))
save('gdis.json',call('world/disasters?start=2000&end=2018'))
save('provenance.json', {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'samples/europe-weather-full.json.gz',ROOT/'samples/europe-weather-observed.json.gz',ROOT/'samples/era5_2000_2025_all_regions.csv',ROOT/'samples/gdis/original.csv']})
for mode in ['hot','cold','wet']:
    candidates=[v for v in rank if v['mode']==mode and v['baseline']['standard_30_year']]
    candidates.sort(key=lambda v:v['row']['precipitation_pct'] if mode=='wet' else abs(v['row']['anomaly']),reverse=True)
    print(mode,[(v['name'],v['row']['date'],round(v['row']['anomaly'],2),round(v['row']['value'],2)) for v in candidates[:8]],flush=True)
