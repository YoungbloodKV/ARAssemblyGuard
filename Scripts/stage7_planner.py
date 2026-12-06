"""Reusable seeded scenario planning; new jobs are pending visual approval."""
import random,copy
import stage7_factory as f
import stage5_spec as av
def request_record(request):
    config=f.sample(**request)
    return {'request':request,'configuration':config,'configuration_sha256':f.digest(config)}
def plan(seed,count=32,difficulty=3,environments=None):
    if not 1<=count<=1000:raise ValueError('Count must be 1..1000')
    kinds=list(environments or f.CAMERAS);assert kinds and all(k in f.CAMERAS for k in kinds)
    rng=random.Random(seed);jobs=[]
    for n in range(count):
        kind=kinds[n%len(kinds)];child=rng.randrange(1,2**31)
        request={'kind':kind,'difficulty':difficulty,'seed':child,'routing_style':'bundled','ar':[]}
        if kind=='industrial':
            request['fault_profile']='missing_module';rule='scoped_missing';scope={'parts':['A07','A08']};question='Which required physical module among A07 and A08 is absent? Ignore AUX equipment and virtual references.';rules=f.MODULE_RULE
            request['camera']={'position':[60,-590,290],'target':[0,-20,245],'fov':58}
        elif kind=='avionics':
            request['fault_profile']='avionics_multiple';rule='multi_fault';scope={'modules':['A07','A08'],'cables':['H08'],'ends':['source']};question='Identify violations involving A07/A08 orientation, their F1/F2 fasteners and H08 source seating.';rules=f.TOPRULE+' H08 source must seat in A08_J1.'
            request['layers']={'3':False,'4':False};request['camera']={'position':[160,-490,300],'target':[130,-20,265],'fov':55}
        elif kind=='aviation':
            on=rng.sample(list(av.LAMPS),rng.randint(3,8));request['equipment']=av.config(on)
            request['equipment']['gauges']={'G1':rng.choice([20.,60.,100.]),'G2':rng.choice([50.,150.,250.]),'G3':rng.choice([-10.,30.,70.])}
            rule='lamps';scope={'lamps':list(av.LAMPS)};question='List illuminated physical indicators L01-L12. Ignore inactive colored lenses, reflections and AUX lamps.';rules=''
        else:
            request['fault_profile']='wheel_fastener';request['camera']={'position':[290,-40,120],'target':[105,0,65],'fov':58}
            rule='scoped_missing';scope={'parts':['WHEEL_L_F'+str(i) for i in range(1,5)]};question='Which fastener is absent at the WHEEL_L F1-F4 mounting sites?';rules='One slotted fastener head is required per fixed F-number site.'
        job=request_record(request);key='request_'+job['configuration_sha256'][:20]
        job['frame_key']=key;job['task']={'family':'CUSTOM_'+str(n+1).zfill(4),'task_id':'t_'+f.opaque(key),'environment':kind,'images':[key],'question':question,'fictional_rules':rules,'rule':rule,'scope':scope,'difficulty':difficulty}
        jobs.append(job)
    return {'factory':'7.2','plan_seed':seed,'count':count,'jobs':jobs,'validation_status':'pending_actual_render_and_visual_review','automatic_publication':False}
