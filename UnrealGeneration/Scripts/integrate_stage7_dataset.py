"""Normalize validated current revisions without touching their source pixels/files."""
from pathlib import Path
import json,hashlib,shutil,collections
from PIL import Image,ImageDraw,ImageFont
import stage7_review_tools as v
from validate_stage6e import preserve
ROOT=v.ROOT;DEST=ROOT/'Dataset/Unified/Stage7_Revision_02'
SOURCES=[('3','Dataset'),('4D','Dataset/Stage4/Revision_02'),('6A','Dataset/Stage6A'),('6B','Dataset/Stage6B'),('6C','Dataset/Stage6C'),('6D','Dataset/Stage6D'),('6E','Dataset/Stage6E/Revision_02')]
ALLOWED={'task_id','images','question','fictional_rules','task_instructions','allowed_answer_format','required_response_format','timestamps_ms'}
def identity(x):return hashlib.sha256(('AAGUnified7:'+x).encode()).hexdigest()[:20]
def approved(stage,gt):
    if stage=='3':
        q=gt['validation'];return q.get('visual_review_status')=='reviewed_by_assistant' and not q.get('manual_review_required') and q.get('image_matches_reference_record')
    return gt.get('validation_status')==('passed_visual_review' if stage=='4D' else 'validated')
def contact_sheets(inputs,inventory):
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17);paths=[]
    for page,start in enumerate(range(0,len(inputs),30),1):
        rows=inputs[start:start+30];im=Image.new('RGB',(1500,220*((len(rows)+2)//3)),(18,24,32));d=ImageDraw.Draw(im)
        for n,m in enumerate(rows):
            x=n%3*500;y=n//3*220;item=inventory[start+n];d.text((x+6,y+5),item['source_stage']+' / '+item['source_id'],font=font,fill='white')
            tw=500//len(m['images'])
            for j,p in enumerate(m['images']):
                image=Image.open(DEST/p).convert('RGB');image.thumbnail((tw,178));im.paste(image,(x+j*tw,y+35))
        path=DEST/('contact_sheet_%02d.png'%page);im.save(path);paths.append(str(path))
    return paths
def integrate():
    preserve();inputs=[];inventory=[];excluded=[];images={};source_hashes={};counts=collections.Counter()
    for stage,folder in SOURCES:
        folder=ROOT/folder;source=v.read(folder/'model_inputs.json');source_hashes[str(folder/'model_inputs.json')]=v.sha(folder/'model_inputs.json')
        for index,m in enumerate(source):
            source_id=m.get('task_id') or Path(m['image']).stem;gp=folder/'ground_truth'/(source_id+'.json');gt=v.read(gp)
            if not approved(stage,gt):excluded.append({'stage':stage,'source_id':source_id,'reason':'not_validated'});continue
            task_id='u_'+identity(stage+':'+source_id);paths=[];hashes=[]
            for rel in m.get('images',[m.get('image')]):
                p=folder/rel;h=v.sha(p);name='images/im_'+h[:24]+'.png';dest=DEST/name;dest.parent.mkdir(parents=True,exist_ok=True)
                with Image.open(p) as im:assert im.size==(1600,900);im.verify()
                if dest.exists():assert v.sha(dest)==h
                else:shutil.copyfile(p,dest)
                paths.append(name);hashes.append(h);images[name]=h;source_hashes[str(p)]=h
            recorded=gt.get('image_sha256') or ([r['png']['sha256'] for r in gt['captures']] if 'captures' in gt else [gt['png']['sha256']] if 'png' in gt else [gt['image_verification']['sha256']])
            assert recorded==hashes,(stage,source_id,'PNG differs from validated evidence')
            normalized={k:val for k,val in m.items() if k in ALLOWED and k not in ['task_id','images']}
            normalized.update(task_id=task_id,images=paths);assert set(normalized)<=ALLOWED
            assert normalized['question']==m['question'];inputs.append(normalized)
            answer=gt.get('reference_answer',gt.get('expected_answer',gt.get('correct_reference_answer')));assert answer is not None
            v.write(DEST/'ground_truth'/(task_id+'.json'),{'task_id':task_id,'reference_answer':answer,'ordered_images':paths,'image_sha256':hashes,'source_stage':stage,'source_id':source_id,'source_ground_truth':str(gp),'source_ground_truth_sha256':v.sha(gp),'original_record':gt,'validation':'Inherited valid source review, source hash and PNG verification; new 6E reviews performed in this checkpoint.'})
            source_hashes[str(gp)]=v.sha(gp);counts[stage]+=1
            inventory.append({'task_id':task_id,'source_stage':stage,'source_id':source_id,'images':paths,'ground_truth':'ground_truth/'+task_id+'.json','environment':gt.get('environment',gt.get('task_definition',{}).get('environment',gt.get('scenario',{}).get('environment'))),'difficulty':gt.get('task_definition',{}).get('difficulty',gt.get('scenario',{}).get('difficulty')),'answerability':gt.get('answerability',gt.get('evidence_visibility','source_review_validated'))})
    assert len({m['task_id'] for m in inputs})==len(inputs)
    v.write(DEST/'model_inputs.json',inputs);v.write(DEST/'source_hashes.json',source_hashes)
    sheets=contact_sheets(inputs,inventory)
    stats={'status':'Stage7_checkpoint','validated_tasks':len(inputs),'target_tasks':120,'stage_counts':dict(counts),'unique_images':len(images),'image_references':sum(len(x['images']) for x in inputs),'multi_image_tasks':sum(len(x['images'])>1 for x in inputs),'temporal_tasks':sum('timestamps_ms' in x for x in inputs),
      'current_sources':SOURCES,'excluded_tasks':excluded,'excluded_revisions':['Dataset/Stage4 original revision','Dataset/Stage6E/Revision_01','Unvalidated baseline/proof-only images and request captures'],
      'images':images,'inventory':inventory,'contact_sheets':sheets,'preservation':preserve(),'model_inputs_sha256':v.sha(DEST/'model_inputs.json'),
      'model_input_policy':'Only images, questions, necessary fictional rules, response formats and timestamps. No answers, seeds, fault categories, difficulty, source stage or internal scene coordinates.',
      'pixel_policy':'Byte-exact copies of actual Unreal screenshots. No AI image generation or image modification.',
      'evaluation_status':'No AI evaluator implemented or run.'}
    v.write(DEST/'manifest.json',stats);v.write(DEST/'statistics.json',{k:val for k,val in stats.items() if k not in ['inventory','images']})
    print(json.dumps({k:stats[k] for k in ['validated_tasks','stage_counts','unique_images','multi_image_tasks','temporal_tasks']}));return stats
if __name__=='__main__':integrate()
