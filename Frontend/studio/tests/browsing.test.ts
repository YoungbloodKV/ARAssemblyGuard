import assert from 'node:assert/strict'
import {browseOrder,filterTasks,emptyFilters,routeURL,readRoute} from '../src/browsing.ts'
import type {Task,Run} from '../src/research.ts'
const task=(id:string,extra:Partial<Task>):Task=>({id,question:'Inspect the component.',rules:'',format:{},timestamps:[],image_count:1,environment:null,capability:null,ar_specific:null,stage:'fixture',display_title:'Inspect equipment',environment_label:'Environment unrecorded',capability_label:null,thumbnail_url:'fixture.jpg',...extra})
const tasks=[task('a',{ar_specific:true,environment:'industrial',environment_label:'Industrial cabinet',capability_label:'Spatial & 3D reasoning',image_count:3}),task('b',{ar_specific:false,environment:'aviation',environment_label:'Instrument trainer',capability_label:'Indicators & controls'}),task('c',{timestamps:[0,500,1000],image_count:3})]
const records=[{resolved_task_id:'a',status:'completed'},{resolved_task_id:'b',status:'api_error'}] as Run[]
const ids=(f:Partial<typeof emptyFilters>)=>filterTasks(tasks,{...emptyFilters,...f},records).map(t=>t.id)
assert.deepEqual(ids({}),['a','b','c'])
assert.deepEqual(ids({search:'CABINET'}),['a'])
assert.deepEqual(ids({environment:'unrecorded'}),['c'])
assert.deepEqual(ids({capability:'Indicators & controls'}),['b'])
assert.deepEqual(ids({capability:'unrecorded'}),['c'])
assert.deepEqual(ids({ar:'ar'}),['a'])
assert.deepEqual(ids({ar:'control'}),['b'])
assert.deepEqual(ids({evidence:'single'}),['b'])
assert.deepEqual(ids({evidence:'multi'}),['a','c'])
assert.deepEqual(ids({evidence:'temporal'}),['c'])
assert.deepEqual(ids({evaluated:'yes'}),['a'])
assert.deepEqual(ids({evaluated:'no'}),['b','c'])
assert.deepEqual(ids({ar:'ar',environment:'aviation'}),[])
const filters={...emptyFilters,search:'A07 & power',capability:'Spatial & 3D reasoning',evidence:'multi'}
const url=routeURL('task',filters,'id / ?')
assert.deepEqual(readRoute(url.slice(1)),{page:'task',task:'id / ?',filters})
assert.equal(readRoute('?page=invalid').page,'home')
assert.deepEqual(readRoute(routeURL('explore',filters).slice(1)).filters,filters)
assert.deepEqual(browseOrder([tasks[2],tasks[1],tasks[0]]).map(t=>t.id),['a','b','c'])
assert.deepEqual(browseOrder([]),[])
console.log('18 gallery filtering / URL / presentation-order assertions passed; no network or model calls.')
