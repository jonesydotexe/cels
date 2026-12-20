"""Run from the CELS dev root with Python 3.11+. No learner records required."""
import csv, hashlib, json, tomllib
from pathlib import Path
root = Path(__file__).resolve().parents[2]
sources = {}
def read(path):
    data = (root/path).read_bytes()
    sources[path] = hashlib.sha256(data).hexdigest()
    return data.decode()
m = tomllib.loads(read('manifest.toml'))
def table(key):
    rows = list(csv.DictReader(read(m['tables'][key]).splitlines(),delimiter='\t'))
    result = {r['id']:r for r in rows}
    if len(rows)!=len(result) or '' in result:
        raise ValueError(key)
    return result
d,s,k,u,a,p,l = map(table,'disciplines subjects skills subskills activities projects levels'.split())
# Each bridge tests readiness for a skill. It does not certify that skill.
bridges = {
'sentence-construction':['Identify who acts','Sam opens a box. Who opens it?','Sam','Model the action and repeat with a different name.'],
'vocabulary-audit':['Match a stable identifier','A1 red, A2 blue. Which label belongs to A2?','blue','Trace a single row from its ID to its label.'],
'verb-agreement':['Recognise speaker number','In Spanish, yo means I and nosotros means we. Which refers to a group?','nosotros','Contrast one speaker with a group.'],
'script-recognition':['Distinguish above from below','A dot sits under a line. Is it above or below the line?','below','Demonstrate both positions with a tactile or enlarged example.'],
'character-analysis':['Locate a component','In the pair A B, which symbol is on the left?','A','Mark the left edge, then split the pair.'],
'addition':['Combine small counts','Two apples and one more make how many?','3','Count three objects one by one.'],
'subtraction':['Find a small difference','You have five tokens and give away two. How many remain?','3','Move two tokens away and count the rest.'],
'linear-equations':['Find a missing addend','What number plus two makes five?','3','Count on from two to five.'],
'descriptive-statistics':['Order three numbers','Put 4, 1 and 3 in increasing order.','1, 3, 4','Choose the smallest first and repeat.'],
'word-segmentation':['Recognise singular and plural','Which means more than one, cat or cats?','cats','Compare one cat with two cats.'],
'source-evaluation':['Separate observation from inference','The path is wet. Does that prove it rained? Explain.','No. Another cause such as a sprinkler is possible.','List two possible causes for one observation.'],
'deductive-reasoning':['Apply a rule','Every red card scores a point. This card is red. Does it score a point?','Yes','Match the card to the condition in the rule.'],
'chord-analysis':['Identify a position in a sequence','The notes are C, D, E. Which comes third?','E','Count positions aloud from one.']}
def build():
    general = {i for i,r in s.items() if d[r['discipline']]['domain']=='general'}
    rows = []
    for i,r in k.items():
        if r['subject'] not in general: continue
        tasks = sorted([t for t in a.values() if u[t['subskill']]['skill']==i],key=lambda t:t['level'])
        sub = [j for j,x in u.items() if x['skill']==i]
        b = bridges[i.removeprefix('k-')]
        rows.append(dict(subject=r['subject'],skill=i,name=r['name'],
            activities=[{key:t[key] for key in ('id','level','project','subskill')} for t in tasks],
            without_primary_activity={j:u[j]['name'] for j in sorted(set(sub)-{t['subskill'] for t in tasks})},
            proposed_bridge=dict(zip(['readiness','prompt','example_answer','support'],b))))
    subjects = {}
    for j in sorted(general):
        tasks = [t for r in rows if r['subject']==j for t in r['activities']]
        levels = sorted({t['level'] for t in tasks})
        subjects[j]=dict(name=s[j]['name'],discipline=s[j]['discipline'],levels=levels,
            earliest=levels[0] if levels else None,missing_L01='L01' not in levels,
            project_links=[i for i,x in p.items() if j in x['subjects'].split(',')])
    return dict(unit='CELS-002',source='jonesydotexe/cels dev',version=m['version'],sha256=sources,
        authority=m['authority'],scope='Primary subskill ownership across all projects. Counts indicate catalogue coverage only.',
        findings=['No explicit prerequisite field in the audited skill, subskill or activity tables.',
        'L01 Arabic dot recognition depends on access to letter shape. Check rendering and access before interpreting errors.',
        'One item cannot establish transfer. Missing L01 is a review flag, not a requirement to fill every level.'],
        proposed_diagnostic=dict(status='Unvalidated optional support, outside the level ladder. No canonical ROSE entries.',
        access='Offer oral or text prompts, keyboard and touch. Preserve the assessed construct. If a symbol cannot be perceived, offer accessible material or defer without penalty.',
        independent='Offer the linked skill task with a worked introduction. Permit topic changes.',
        assisted='Offer support and retry with a different example.',
        incorrect='Explain the correction and offer an opt-in error-book entry for tomorrow.',
        skip_or_access_barrier='Leave unassessed. No lapse or review penalty.',
        privacy='Session only by default. Save locally by consent. Export or erase by profile.',
        mastery='No automatic mastery changes or promotion. Require independent transfer and delayed evidence.'),
        subjects=subjects,skills=rows)
if __name__=='__main__':
    print(json.dumps(build(),indent=2,ensure_ascii=False))
