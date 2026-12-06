import {useEffect,useRef,useState} from 'react'
import './App.css'
import './Playground.css'
import Gallery,{ChallengeCard} from './Gallery'
import TaskWorkspace from './TaskWorkspace'
import HistoryView from './HistoryView'
import FactoryPage from './FactoryPage'
import GuideTools from './GuideTools'
import {Mark} from './Response'
import {api,type Task,type Provider,type Run,type History} from './research'
import {browseOrder,filterTasks,readRoute,routeURL,type Filters,type Page} from './browsing'

export default function App(){
 const [route,setRoute]=useState(()=>readRoute(location.search)),[tasks,setTasks]=useState<Task[]>([]),[models,setModels]=useState<Provider[]>([]),[history,setHistory]=useState<History|null>(null)
 const [loading,setLoading]=useState(true),[error,setError]=useState(''),[limit,setLimit]=useState(24),[guideReset,setGuideReset]=useState(0),[token,setToken]=useState(''),[runs,setRuns]=useState<Record<string,Run[]>>({})
 const pendingScroll=useRef<number|null>(null),galleryScroll=useRef(0),routeRef=useRef(route);routeRef.current=route
 const records=history?.records||[],matching=filterTasks(tasks,route.filters,records),task=tasks.find(t=>t.id===route.task),at=matching.findIndex(t=>t.id===route.task)
 const page=route.page
 async function refreshHistory(){try{setHistory(await api<History>('/api/history'))}catch(e){setError((e as Error).message)}}
 useEffect(()=>{Promise.all([api<Task[]>('/api/gallery'),api<Provider[]>('/api/ai/models'),api<History>('/api/history')]).then(([ts,ms,h])=>{setTasks(browseOrder(ts));setModels(ms);setHistory(h);setLoading(false)}).catch(e=>{setError((e as Error).message);setLoading(false)})},[])
 useEffect(()=>{const before=window.history.scrollRestoration;window.history.scrollRestoration='manual';return()=>{window.history.scrollRestoration=before}},[])
 useEffect(()=>{const pop=()=>{setGuideReset(n=>n+1);pendingScroll.current=window.history.state?.scroll??0;setLimit(window.history.state?.limit||24);setRoute(readRoute(location.search))};window.addEventListener('popstate',pop);return()=>window.removeEventListener('popstate',pop)},[])
 useEffect(()=>{if(pendingScroll.current!==null&&!loading){const y=pendingScroll.current;pendingScroll.current=null;requestAnimationFrame(()=>window.scrollTo({top:y}))}},[route,loading])
 function navigate(next:Page,id='',guided=false){
  const old=routeRef.current;if(old.page==='explore')galleryScroll.current=window.scrollY
  window.history.replaceState({...window.history.state,scroll:window.scrollY,limit},'',location.href)
  if(!guided)setGuideReset(n=>n+1)
  const scroll=next==='explore'?galleryScroll.current:0
  window.history.pushState({scroll,limit,fromGallery:old.page==='explore'},'',routeURL(next,old.filters,id));pendingScroll.current=scroll;setRoute({...old,page:next,task:id});setError('')
 }
 function open(t:Task,run?:Run){if(run)setRuns(p=>({...p,[t.id]:[run]}));navigate('task',t.id)}
 function back(){if(window.history.state?.fromGallery)window.history.back();else navigate('explore')}
 function filters(f:Filters){setLimit(24);setRoute(r=>({...r,filters:f}));window.history.replaceState({...window.history.state,limit:24},'',routeURL('explore',f))}
 function random(){if(matching.length)open(matching[Math.floor(Math.random()*matching.length)])}
 const featured=['industrial','aviation','gear','pcb'].map(e=>tasks.find(t=>t.environment===e&&(e==='industrial'?t.ar_specific:true))).filter((t):t is Task=>!!t)
 const taskRuns=task?(runs[task.id]||records.filter(r=>r.resolved_task_id===task.id)):[]
 return <div className="app-shell"><header className="topbar"><a className="brand" href="/" onClick={e=>{e.preventDefault();navigate('home')}} aria-label="ARAssemblyGuard home"><Mark/><span>ARAssemblyGuard<small>VISUAL REASONING STUDIO</small></span></a><nav aria-label="Main navigation">{(['home','explore','factory','history'] as const).map(p=><a key={p} href={routeURL(p,route.filters)} className={page===p||(page==='task'&&p==='explore')?'active':''} aria-current={page===p?'page':undefined} onClick={e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();navigate(p);if(p==='history')void refreshHistory()}}>{p==='factory'?'Task Factory':p[0].toUpperCase()+p.slice(1)}</a>)}</nav><span className="local-tag"><i/> Research playground</span></header>
 {error&&<div className="error" role="alert">{error}<button onClick={()=>setError('')} aria-label="Dismiss error">×</button></div>}
 <GuideTools home={page==='home'} page={page} resetSignal={guideReset} onSelect={(id,saved)=>{setRuns(r=>({...r,[id]:saved as Run[]}));navigate('task',id,true)}}/>
 {loading?<main className="loading">Opening the original evidence library…</main>:page==='home'?<main className="home"><section className="hero"><div className="hero-copy"><span className="eyebrow">— PHYSICAL REALITY. VIRTUAL GUIDANCE.</span><h1>Beyond what<br/>is <em>visible.</em></h1><p>Can artificial intelligence distinguish physical reality from virtual guidance?</p><div className="hero-actions"><button className="primary" onClick={()=>navigate('explore')}>Explore the benchmark ↗</button><button className="text-button" onClick={random}>⇄ Random challenge</button></div><div className="hero-footnote">Original Unreal images. Independent references. {tasks.length} validated challenges.</div></div><div className="hero-evidence">{featured[0]&&<a className="hero-image" href={routeURL('task',route.filters,featured[0].id)} onClick={e=>{e.preventDefault();open(featured[0])}}><img src={featured[0].thumbnail_url} alt="Original Unreal industrial evidence"/><span><i/> ORIGINAL UNREAL CAPTURE <b>↗</b></span></a>}<div className="image-caption"><span>THE INSPECTION BENCH</span><p>Look closer. Question the overlay.</p></div></div></section><section className="featured-challenges"><div className="section-heading"><div><span className="eyebrow">A FEW PLACES TO BEGIN</span><h2>One question. Many ways to see.</h2></div><button className="text-button" onClick={()=>navigate('explore')}>View all challenges →</button></div><div className="challenge-grid featured">{featured.map(t=><ChallengeCard key={t.id} task={t} onOpen={open} href={routeURL('task',route.filters,t.id)}/>)}</div></section><section className="factory-teaser"><span className="eyebrow">BEHIND THE EVIDENCE</span><div><h2>A factory for visual questions.</h2><p>Configure physical equipment and virtual guidance independently. Render new Unreal evidence, calculate reference answers, then review before publication.</p></div><button onClick={()=>navigate('factory')}>Visit Task Factory ↗</button></section></main>:
 page==='explore'?<Gallery tasks={tasks} matching={matching} records={records} filters={route.filters} onFilters={filters} onOpen={open} limit={limit} setLimit={setLimit} onRandom={random}/>:
 page==='task'?task?<TaskWorkspace key={task.id} task={task} models={models} records={records} runs={taskRuns} setRuns={update=>setRuns(previous=>({...previous,[task.id]:update(previous[task.id]||[])}))} token={token} onBack={back} onPrevious={at>0?()=>open(matching[at-1]):undefined} onNext={at>=0&&at<matching.length-1?()=>open(matching[at+1]):undefined} onEvaluated={refreshHistory}/>:<main className="empty-gallery"><h1>Challenge unavailable</h1><p>This identifier is not in the validated library.</p><button onClick={()=>navigate('explore')}>Back to Explore</button></main>:
 page==='factory'?<FactoryPage token={token} setToken={setToken} onOpen={id=>{const t=tasks.find(t=>t.id===id);if(t)open(t)}}/>:
 <HistoryView history={history} tasks={tasks} onOpen={open} onRefresh={refreshHistory}/>}
 <footer className="footer"><span>ARAssemblyGuard <small>/ Synthetic Visual Task Factory</small></span><span>Fictional inspection environments. Research evidence, not safety certification. <a href="/api/notices" target="_blank" rel="noreferrer">Third-party attribution</a></span></footer></div>
}

