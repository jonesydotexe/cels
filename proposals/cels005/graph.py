"""Proposed CELS General graph. Python 3.11+, no dependencies."""
import json
from pathlib import Path
from graphlib import TopologicalSorter
ROOT=Path(__file__).resolve().parent
def build(audit):
    nodes=[]; edges=[]
    for r in audit['skills']:
        k=r['skill']; b=r['proposed_bridge']; key='prep-'+k[2:]
        nodes.extend([dict(id=key,kind='readiness',name=b['readiness'],support=b['support']),
                      dict(id=k,kind='skill',name=r['name'],subject=r['subject'],
                           activities=[t['id'] for t in r['activities']])])
        edges.append(dict(source=key,target=k,kind='suggested_prerequisite',reason=b['readiness']))
    for x,y,why in [
        ('addition','subtraction','Use an addition fact to check a difference.'),
        ('subtraction','linear-equations','Undo an added constant by subtracting it from both sides.'),
        ('word-segmentation','verb-agreement','Look for endings when comparing verb forms.'),
        ('source-evaluation','deductive-reasoning','Separate stated evidence from a conclusion.')]:
        edges.append(dict(source='k-'+x,target='k-'+y,kind='related_practice',reason=why))
    return dict(schema='cels.general.v1',status='proposed',source=audit['version'],nodes=nodes,edges=edges)
def validate(g):
    if g['status']!='proposed' or g['schema']!='cels.general.v1':raise ValueError('authority or schema')
    ids={n['id']:n['kind'] for n in g['nodes']}
    if len(ids)!=len(g['nodes']) or not all(ids):raise ValueError('duplicate or empty ID')
    deps={i:[] for i in ids}; pairs=set()
    for e in g['edges']:
        a,b=e['source'],e['target']
        if a not in ids or b not in ids or a==b or (a,b) in pairs:raise ValueError('invalid endpoints')
        pairs.add((a,b))
        if e['kind']=='suggested_prerequisite':deps[b].append(a)
        elif e['kind']!='related_practice':raise ValueError('unknown relation')
    tuple(TopologicalSorter(deps).static_order())
    for i,kind in ids.items():
        if kind=='skill':
            if 'prep-'+i[2:] not in deps[i]: raise ValueError('missing readiness')
        elif kind!='readiness' or deps[i]: raise ValueError('invalid readiness')
    return deps
def recommend(g,skill,outcome,marks=None):
    deps=validate(g); marks={} if marks is None else marks
    skills={n['id']:n for n in g['nodes'] if n['kind']=='skill'}
    if skill not in skills or any(k not in skills or v not in ('M0','M1','M2','M3','M4','M5') for k,v in marks.items()):
        raise ValueError('invalid skill or judgement')
    if outcome in ('Skipped','Access barrier'):
        return dict(action='defer' if outcome=='Skipped' else 'offer_access_support')
    if outcome in ('Correct with a hint','Needs practice'):
        return dict(action='worked_example_then_retry',suggestions=[i for i in deps[skill] if marks.get(i,'M0') in ('M0','M1','M2')])
    if outcome!='Correct independently':raise ValueError('unknown outcome')
    return dict(action='try_transfer' if marks.get(skill) in ('M3','M4','M5') else 'introduce_skill',
                skill=skill,related=[e['target'] for e in g['edges'] if e['kind']=='related_practice' and e['source']==skill and marks.get(e['target'],'M0') in ('M0','M1','M2')])
def canvas(g):
    validate(g)
    order='addition subtraction linear-equations word-segmentation verb-agreement source-evaluation deductive-reasoning sentence-construction vocabulary-audit script-recognition character-analysis descriptive-statistics chord-analysis'.split()
    nodes=[];edges=[]
    for n in g['nodes']:
        prep=n['kind']=='readiness'
        nodes.append(dict(id=n['id'],x=0 if prep else 550,y=order.index(n['id'].split('-',1)[1])*240,
            width=350,height=145,color='5' if prep else '6',type='text',
            text=n['name']+'\n\nProposed · '+n['kind']+'\n'+n.get('support',n['id'])))
    for j,e in enumerate(g['edges']):
        pre=e['kind']=='suggested_prerequisite'
        edges.append(dict(id='link-'+str(j),fromNode=e['source'],toNode=e['target'],fromSide='right' if pre else 'bottom',
            toSide='left' if pre else 'top',toEnd='arrow',label='Suggested first' if pre else 'Optional practice'))
    return dict(nodes=nodes,edges=edges)
if __name__=='__main__':
    from .audit_general import build as audit
    g=build(audit())
    for name,data in [('CELS-004.json',g),('CELS-004.canvas',canvas(g))]:
        (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
