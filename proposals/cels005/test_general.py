import unittest
from . import audit_general as g

class General(unittest.TestCase):
    def setUp(self):
        self.report=g.build()
        self.rows=self.report['skills']
    def test_scope(self):
        self.assertEqual(list(g.l),[f'L{i:02}' for i in range(1,13)])
        self.assertEqual(len(g.a),96)
        self.assertEqual(len(self.report['subjects']),11)
        self.assertEqual(len(self.rows),13)
    def test_primary_links(self):
        ids=[t['id'] for r in self.rows for t in r['activities']]
        self.assertEqual(len(set(ids)),17)
        self.assertEqual(len(ids),17)
        for r in self.rows:
            for t in r['activities']:
                self.assertIn(r['subject'],g.p[t['project']]['subjects'].split(','))
                self.assertIn(t['level'],g.l)
    def test_gaps(self):
        self.assertEqual([i for i,r in self.report['subjects'].items() if not r['missing_L01']],['s-arabic'])
        gaps={j for r in self.rows for j in r['without_primary_activity']}
        self.assertEqual(len(gaps),6)
        self.assertFalse(gaps & {t['subskill'] for t in g.a.values()})
    def test_bridges(self):
        self.assertEqual(len(g.bridges),len(self.rows))
        for r in self.rows:
            self.assertTrue(all(r['proposed_bridge'].values()))
            self.assertEqual(len(r['proposed_bridge']),4)
