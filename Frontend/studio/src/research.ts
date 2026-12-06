export type Task={id:string;stage:string;question:string;rules:string;format:unknown;timestamps:(number|null)[];image_count:number;environment:string|null;capability:string|null;ar_specific:boolean|null;display_title:string;environment_label:string;capability_label:string|null;thumbnail_url:string;thumbnail_view_index?:number}
export type Provider={id:string;provider:string;model:string;configured:boolean;selectable:boolean;availability:string;pricing:{input_per_million:number;output_per_million:number}|null;pricing_valid_through:string|null}
export type Score={correct:boolean;field_accuracy:number|null;missing_fields:string[];unexpected_fields:string[];detailed_field_results:Record<string,boolean>}
export type Diagnostics={strict:Score;normalized:Score;format_normalized:boolean;classification:string;canonical_fault_metrics?:unknown;temporal_metrics?:unknown}
export type Run={run_id:string;task_id:string;resolved_task_id:string;model:string;provider:string;status:string;prediction?:Record<string,unknown>;raw_prediction?:string;latency_seconds?:number;estimated_cost_usd?:number|null;diagnostics?:Diagnostics;timestamp?:string;error_type?:string;model_id?:string;usage?:Record<string,unknown>;cost_note?:string}
export type Summary={runs:number;completed:number;unique_evaluated_tasks:number;strict_accuracy:number|null;normalized_accuracy:number|null;known_cost_usd:number;runs_without_recorded_cost:number;scope:string}
export type History={records:Run[];summary:Summary;per_model:Record<string,Summary>}
export type Consent={authorization_token:string;models:Record<string,string>;image_count:number;notice:string;task_id:string}
export type Config={environment:string;seed:number;ar:string;view:string;optics:string;cover:string;background:boolean;foreground:boolean}
export const pretty=(s:string)=>s.replaceAll('_',' ')
export const pct=(n:number|null|undefined)=>n==null?'—':`${(n*100).toFixed(1)}%`
export const img=(id:string,n=0)=>`/api/tasks/${encodeURIComponent(id)}/images/${n}`
export async function api<T>(url:string,options?:RequestInit):Promise<T>{const r=await fetch(url,options);if(!r.ok){let m=`Request failed (${r.status})`;try{const e=await r.json();if(typeof e.detail==='string')m=e.detail}catch{/* use status */}throw new Error(m)}return r.json()}
export const post=(b:unknown):RequestInit=>({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})
