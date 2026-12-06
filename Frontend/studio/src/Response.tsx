import {pretty,pct,type Run} from './research'
export function Mark(){return <svg width="30" height="34" viewBox="0 0 24 26" fill="none" stroke="currentColor" strokeWidth="1.4" aria-hidden="true"><path d="m12 2 9 5v12l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v12M8 4l9 5"/></svg>}
export function Readable({value}:{value:unknown}){
  if(value===null)return <span className="muted">Not determined</span>
  if(typeof value==='boolean')return <span>{value?'Yes':'No'}</span>
  if(Array.isArray(value))return value.length?<ul className="answer-list">{value.map((v,i)=><li key={i}><Readable value={v}/></li>)}</ul>:<span className="muted">None</span>
  if(typeof value==='object')return <dl className="answer-fields">{Object.entries(value as Record<string,unknown>).map(([k,v])=><div key={k}><dt>{pretty(k)}</dt><dd><Readable value={v}/></dd></div>)}</dl>
  return <span>{String(value).replaceAll('_',' ')}</span>
}
export function Response({run:r}:{run:Run}){
  const d=r.diagnostics,p=r.prediction||{},obs=p.observations||p.supporting_observation,a=Object.fromEntries(Object.entries(p).filter(([k])=>!['observations','supporting_observation'].includes(k)))
  return <article className="response"><div className="response-head"><div><span className="eyebrow">{r.provider}</span><h3>{r.model}</h3></div><span className={`badge ${d?.normalized.correct?'good':''}`}>{r.status==='completed'?(d?.strict.correct?'Match':d?.normalized.correct?'Format difference':'Answer mismatch'):pretty(r.status)}</span></div>
    {r.status==='running'?<p className="pulse">Inspecting the supplied evidence…</p>:r.status==='api_error'?<p>Provider request failed{r.error_type?` (${r.error_type})`:''}. No answer has been substituted.</p>:r.status==='invalid_response'?<p>No valid answer object was returned. Inspect the original response below.</p>:<Readable value={a.type==='JSON object'&&a.fields?a.fields:a}/>}
    {obs!=null&&<details className="observation"><summary>Supporting observations</summary><p>{String(obs)}</p></details>}
    {d&&<><div className="scoreline"><span>Strict<b>{d.strict.correct?'Pass':'Fail'}</b></span><span>Format-normalized<b>{d.normalized.correct?'Pass':'Fail'}</b></span><span>Fields<b>{pct(d.normalized.field_accuracy)}</b></span></div><p className="fine">{d.classification==='format_mismatch'?'Answer values match after the documented wrapper normalization.':d.strict.correct?'Answer matches the independent reference.':'A mismatch requires review; it is not automatically a visual-perception failure.'}</p></>}
    <div className="run-meta"><span>{r.latency_seconds!=null?`${r.latency_seconds.toFixed(2)} s`:'Latency pending'}</span><span>{r.estimated_cost_usd!=null?`Standard-rate estimate $${r.estimated_cost_usd.toFixed(6)}`:'Cost not recorded'}</span></div>
    {r.usage&&<details><summary>Reported token usage & cost basis</summary><Readable value={r.usage}/><p className="fine">{r.cost_note}</p></details>}<details><summary>Scoring & original response</summary>{d&&<><Readable value={{missing_fields:d.normalized.missing_fields,unexpected_fields:d.normalized.unexpected_fields,field_results:d.normalized.detailed_field_results}}/>{d.canonical_fault_metrics!=null&&<><h4>Separate fault metrics</h4><Readable value={d.canonical_fault_metrics}/></>}{d.temporal_metrics!=null&&<><h4>Temporal metrics</h4><Readable value={d.temporal_metrics}/></>}</>}<pre>{r.raw_prediction||JSON.stringify(p,null,2)}</pre></details></article>
}
