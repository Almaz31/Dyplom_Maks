import {useEffect, useState} from 'react';
import {LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, BarChart, Bar, ReferenceLine} from 'recharts';
import {api, post, format, downloadBlob, type Metric} from './api';
import {metrics, coefficient, type Source} from './analysisTypes';
import {UkraineMap} from './UkraineMap';
import TerritorySearch from './TerritorySearch';
import {ChartCard} from './Analytics';
import {useQueryState, updateQuery} from './navigation';

type Row={date:string;value:number|null;trend:number|null;seasonal:number|null;cycle:number|null;residual:number|null};
type Result={rows:Row[];per_decade:number|null;residual_sd:number|null;complete:number;total:number;
 residual_acf:{lag:number;value:number|null;pairs:number}[];
 monthly:{month:number;count:number;mean:number|null;early:number|null;late:number|null;change:number|null;per_decade:number|null}[];
 early_period:number[];late_period:number[];meta:{source:string;location:string;spatial_kind:string;latitude?:number;longitude?:number};
 filters:{region:string;metric:Metric;start:string;end:string}};
const monthNames=['Січень','Лютий','Березень','Квітень','Травень','Червень','Липень','Серпень','Вересень','Жовтень','Листопад','Грудень'];
export default function TimeSeriesAnalysis({sources,initialSource,initialLocation}:{sources:Source[];initialSource?:Source;initialLocation:string}){
 const [sourceId,setSourceId]=useQueryState('ts_source',()=>initialSource?.id||'era5');
 const source=sources.find(s=>s.id===sourceId);
 const [options,setOptions]=useState<{regions:Record<string,string>;start:string;end:string}|null>(null);
 const [region,setRegion]=useQueryState('ts_region',()=>initialLocation||'UA-46');
 const [metricChoice,setMetric]=useQueryState('ts_metric',()=>initialSource?.variables[0]||'temperature');
 const metric:Metric=Object.hasOwn(metrics,metricChoice)?metricChoice as Metric:'temperature';
 const [start,setStart]=useQueryState('ts_start',()=>source?.start||'2000-01');
 const [end,setEnd]=useQueryState('ts_end',()=>source?.end||'2025-12');
 const [result,setResult]=useState<Result|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 useEffect(()=>{const c=new AbortController();api<typeof options>('/time-series/options',{signal:c.signal}).then(setOptions).catch(e=>{if(e.name!=='AbortError')setError(e.message)});return()=>c.abort()},[]);
 const key=JSON.stringify({sourceId,region,metric,start,end});
 useEffect(()=>updateQuery({ts_region:region,ts_metric:metric,ts_start:start,ts_end:end}),[region,metric,start,end]);
 useEffect(()=>{setResult(null);setError('');setBusy(false)},[key]);
 const [request,setRequest]=useState({key:'',nonce:0});
 useEffect(()=>{
  if(!request.nonce || request.key!==key)return;
  const c=new AbortController();setBusy(true);setResult(null);setError('');
  const endpoint=sourceId==='era5'?'/time-series/report':'/analytics/decomposition';
  api<Result>(endpoint,{...post({source:sourceId,location:region,region,metric,start,end}),signal:c.signal}).then(setResult)
   .catch(e=>{if(e.name!=='AbortError')setError(e.message)}).finally(()=>{if(!c.signal.aborted)setBusy(false)});
  return()=>c.abort();
 // A changed selection cancels the old request; calculation requires the button.
 },[request,key]);
 const unit=metrics[metric].unit;
 function exportCsv(){if(!result)return;const fields=['date','value','trend','seasonal','cycle','residual'] as const;
  downloadBlob(new Blob(['\uFEFF'+[fields.join(','),...result.rows.map(r=>fields.map(k=>r[k]??'').join(','))].join('\n')],{type:'text/csv;charset=utf-8'}),`decomposition-${region}-${metric}.csv`)}
 return <section className="time-series-analysis">
  <h2>Тренд і складові часового ряду</h2>
  <p className="analysis-insight">Розклад вибраного датасету на тренд, сезонність, циклічну та залишкову компоненти. Оберіть готовий набір або власний імпортований CSV. Для ERA5 додатково доступна історія від 1960 року.</p>
  <div className="disaster-filters">
   <label>Датасет<select aria-label="Джерело часового ряду" value={sourceId} onChange={e=>{const s=sources.find(s=>s.id===e.target.value);if(!s)return;setSourceId(s.id);setRegion(s.locations[0]?.id||'');setMetric(s.variables[0]);setStart(s.start);setEnd(s.end)}}>{sources.map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></label>
   <label>Територія<TerritorySearch label="Область часового ряду" options={source?.locations||[]} value={region} onChange={setRegion}/></label>
   <label>Показник<select aria-label="Показник часового ряду" value={metric} onChange={e=>setMetric(e.target.value as Metric)}>{(source?.variables||[]).map(id=><option key={id} value={id}>{metrics[id].label}</option>)}</select></label>
   <label>Від<input aria-label="Початок часового ряду" type="month" min={sourceId==='era5'?'1960-01':source?.start} max={end} value={start} onChange={e=>setStart(e.target.value)}/></label>
   <label>До<input aria-label="Кінець часового ряду" type="month" min={start} max={sourceId==='era5'?options?.end:source?.end} value={end} onChange={e=>setEnd(e.target.value)}/></label>
   <button className="primary" disabled={busy||!source} onClick={()=>setRequest(r=>({key,nonce:r.nonce+1}))}>Розрахувати розклад</button>
  </div>
  {source&&source.id!=='nasa'&&<UkraineMap values={{}} selected={region} onSelect={id=>{if(source.locations.some(l=>l.id===id))setRegion(id)}} regions={Object.fromEntries(source.locations.map(l=>[l.id,l.name]))} unit={unit} scale={[0,1]} metric={metric}/>}
  {busy&&<p role="status" className="analysis-status">Обчислюємо складові набору «{source?.name}». {sourceId==='era5'&&'Розширена історія ERA5 завантажується за потреби та кешується.'}</p>}
  {error&&<div role="alert" className="error"><p>{error}</p><button className="secondary" onClick={()=>{setError('');if(source){setStart(source.start);setEnd(source.end)}}}>Обрати період датасету</button></div>}
  {result&&<>
   <div className="analysis-report"><h3>{result.meta.location} · {metrics[metric].label} · {start} — {end}</h3>
    <p>Тенденція: {format(result.per_decade)} {unit} за десятиліття. {result.per_decade==null?'Недостатньо даних.':result.per_decade>0?'Зростання.':result.per_decade<0?'Зниження.':'Сталий рівень.'} Це описова оцінка, без перевірки статистичної значущості.</p>
    <p>{result.complete} із {result.total} повних місяців. Стандартне відхилення залишку: {format(result.residual_sd)} {unit}.</p>
    <p>{source?.name} · {result.meta.source}. {result.meta.spatial_kind}{result.meta.latitude!=null&&result.meta.longitude!=null?`: ${result.meta.latitude}°, ${result.meta.longitude}°`:''}. Температура — середня за місяць; опади — сума за місяць.</p>
   </div>
   <button className="secondary" onClick={exportCsv}>Завантажити складові CSV</button>
   {([['value','Початковий ряд і тренд'],['seasonal','Сезонна компонента · період 12 місяців'],['cycle','Циклічна компонента'],['residual','Випадкова компонента · залишкові коливання']] as const).map(([field,title])=><ChartCard key={field} title={title} note={field==='cycle'?'Відхилення згладженого ряду від лінійного тренду; не доказ регулярного природного циклу.':field==='residual'?'Залишок обчислено з даних; випадкові числа не додаються. Перші й останні 6 місяців не мають центрованого згладжування.':'Адитивна модель Y = T + S + C + E.'}>
    <ResponsiveContainer width="100%" height="100%"><LineChart data={result.rows}><CartesianGrid vertical={false}/><XAxis dataKey="date" minTickGap={60}/><YAxis width={65}/><Tooltip formatter={v=>`${format(Number(v))} ${unit}`}/><Legend/><Line dataKey={field} name={title} stroke="#488576" dot={false} connectNulls={false} isAnimationActive={false}/>{field==='value'&&<Line dataKey="trend" name="Лінійний тренд" stroke="#c18345" strokeWidth={3} dot={false} isAnimationActive={false}/>}</LineChart></ResponsiveContainer>
   </ChartCard>)}
   <ChartCard title="Автокореляція випадкової компоненти" note="Лаги 1–24 місяці. Вибіркова автокореляція показує залежність залишків між місяцями на заданій календарній відстані. Графік не є формальним тестом білого шуму; пропуски не стискають календарну вісь.">
    <ResponsiveContainer width="100%" height="100%"><BarChart data={result.residual_acf}><CartesianGrid vertical={false}/><XAxis dataKey="lag"/><YAxis domain={[-1,1]}/><Tooltip formatter={v=>coefficient(Number(v))}/><ReferenceLine y={0}/><Bar dataKey="value" name="Автокореляція" fill="#83a89a"/></BarChart></ResponsiveContainer>
   </ChartCard>
   <ChartCard title="Порівняння календарних місяців" note={`Середні місячні значення: ${result.early_period.join('–')} та ${result.late_period.join('–')}. Періоди не перекриваються; для опадів порівнюються середні місячні суми.`}>
    <ResponsiveContainer width="100%" height="100%"><BarChart data={result.monthly.map(r=>({...r,name:monthNames[r.month-1]}))}><CartesianGrid vertical={false}/><XAxis dataKey="name" tickFormatter={v=>v.slice(0,3)}/><YAxis/><Tooltip/><Legend/><Bar dataKey="early" name={result.early_period.join('–')} fill="#83a89a"/><Bar dataKey="late" name={result.late_period.join('–')} fill="#c99758"/></BarChart></ResponsiveContainer>
   </ChartCard>
   <div className="analysis-table"><table><caption>Порівняння місяців · {unit}; тенденція окремо для кожного календарного місяця</caption><thead><tr><th>Місяць</th><th>Кількість років</th><th>Середнє</th><th>Ранній період</th><th>Пізній період</th><th>Різниця</th><th>За десятиліття</th></tr></thead><tbody>{result.monthly.map(r=><tr key={r.month}><th>{monthNames[r.month-1]}</th><td>{r.count}</td><td>{format(r.mean)}</td><td>{format(r.early)}</td><td>{format(r.late)}</td><td>{format(r.change)}</td><td>{format(r.per_decade)}</td></tr>)}</tbody></table></div>
  </>}
 </section>
}
