import type {Task,Run} from './research'
export type Page='home'|'explore'|'task'|'factory'|'history'
export type Filters={search:string;environment:string;capability:string;evidence:string;ar:string;evaluated:string}
export const emptyFilters:Filters={search:'',environment:'',capability:'',evidence:'',ar:'',evaluated:''}
export function browseOrder(tasks:Task[]){
 const order=['industrial','aviation','gear','pcb','infrastructure','avionics','cabinet','portable',null]
 const groups=order.map(e=>tasks.filter(t=>t.environment===e)),known=new Set(order)
 groups.push(tasks.filter(t=>!known.has(t.environment)))
 const output:Task[]=[];for(let i=0;output.length<tasks.length;i++)for(const group of groups)if(group[i])output.push(group[i])
 return output
}
export function readRoute(search:string){
 const p=new URLSearchParams(search),candidate=p.get('page')||'home'
 return {page:(['home','explore','task','factory','history'].includes(candidate)?candidate:'home') as Page,task:p.get('task')||'',filters:Object.fromEntries(Object.keys(emptyFilters).map(k=>[k,p.get(k)||''])) as Filters}
}
export function routeURL(page:Page,filters:Filters,task=''){
 const p=new URLSearchParams();if(page!=='home')p.set('page',page);if(task&&page==='task')p.set('task',task)
 for(const [k,v] of Object.entries(filters))if(v)p.set(k,v)
 return '/'+(p.size?'?'+p.toString():'')
}
export function filterTasks(tasks:Task[],filters:Filters,records:Run[]){
 const evaluated=new Set(records.filter(r=>r.status==='completed').map(r=>r.resolved_task_id)),q=filters.search.trim().toLocaleLowerCase()
 return tasks.filter(t=>(!q||[t.display_title,t.question,t.id,t.environment_label,t.capability_label||''].join(' ').toLocaleLowerCase().includes(q))&&
  (!filters.environment||t.environment===filters.environment||filters.environment==='unrecorded'&&!t.environment)&&
  (!filters.capability||t.capability_label===filters.capability||filters.capability==='unrecorded'&&!t.capability_label)&&
  (!filters.evidence||(filters.evidence==='single'?t.image_count===1:filters.evidence==='multi'?t.image_count>1:t.timestamps.length>0))&&
  (!filters.ar||(filters.ar==='ar'?t.ar_specific===true:t.ar_specific===false))&&
  (!filters.evaluated||(filters.evaluated==='yes'?evaluated.has(t.id):!evaluated.has(t.id))))
}
