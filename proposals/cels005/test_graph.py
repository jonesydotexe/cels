from . import audit_general
from .graph import ROOT,build,validate,recommend,canvas,json
from graphlib import CycleError
import unittest
class General(unittest.TestCase):
    def setUp(self):
        self.g=json.loads((ROOT/'CELS-004.json').read_text())
        self.k='k-addition'
    def test_mapping(self):
        self.assertEqual(self.g,build(audit_general.build()))
        self.assertEqual(len(validate(self.g)),26)
        self.assertEqual(sum(n['kind']=='skill' for n in self.g['nodes']),13)
        self.assertEqual(len(self.g['edges']),17)
    def test_cycle(self):
        for a,b in [('addition','subtraction'),('subtraction','linear-equations'),('linear-equations','addition')]:
            self.g['edges'].append(dict(source='prep-'+a,target='prep-'+b,kind='suggested_prerequisite'))
        with self.assertRaises(CycleError):validate(self.g)
    def test_dangling(self):
        self.g['edges'][0]['target']='missing'
        with self.assertRaises(ValueError):validate(self.g)
    def test_duplicate(self):
        self.g['nodes'].append(self.g['nodes'][0])
        with self.assertRaises(ValueError):validate(self.g)
    def test_no_penalty(self):
        for outcome,action in [('Skipped','defer'),('Access barrier','offer_access_support')]:
            self.assertEqual(recommend(self.g,self.k,outcome),dict(action=action))
    def test_support(self):
        for n in self.g['nodes']:
            if n['kind']=='skill':
                for o in ['Correct with a hint','Needs practice']:
                    self.assertEqual(recommend(self.g,n['id'],o)['suggestions'],['prep-'+n['id'][2:]])
    def test_adaptation(self):
        for i in range(6):
            marks={self.k:'M'+str(i),'k-subtraction':'M5'}
            before=marks.copy()
            r=recommend(self.g,self.k,'Correct independently',marks)
            self.assertEqual(r['action'],'try_transfer' if i>=3 else 'introduce_skill')
            self.assertEqual(r['related'],[])
            self.assertEqual(marks,before)
        self.assertEqual(recommend(self.g,self.k,'Correct independently')['related'],['k-subtraction'])
    def test_invalid(self):
        for args in [('missing','Skipped',{}),(self.k,'invalid',{}),(self.k,'Skipped',{self.k:'M6'})]:
            with self.assertRaises(ValueError):recommend(self.g,*args)
    def test_portability(self):
        c=canvas(self.g)
        self.assertEqual(c,json.loads((ROOT/'CELS-004.canvas').read_text()))
        self.assertEqual(len({(n['x'],n['y']) for n in c['nodes']}),26)
        self.assertFalse(any(x in json.dumps(c) for x in ['marks','learner','response','outcome']))
