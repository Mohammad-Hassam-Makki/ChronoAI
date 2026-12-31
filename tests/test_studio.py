import unittest
from studio import dataset,process,audit,cp_model


class Studio(unittest.TestCase):
    def setUp(self):
        self.d=dataset()
        self.d['events']=[dict(g='S1-A1',s='A1',c='CC',title='Example',d=0,t=480,l=75,r='R1',f='T1',core=True,move=True),
                          dict(g='S1-D1',s='D1',c='CC',title='Example',d=0,t=570,l=75,r='R2',f='T2',core=True,move=True)]

    def test_room_size(self):
        self.d.update(sizes={'S1-A1':50},caps={'R1':30,'R2':60})
        self.assertEqual(audit(self.d)['issues'][0][2],'Too few seats')
        out=process(self.d,'repair')
        self.assertEqual(out['events'][0]['r'],'R2')
        self.assertFalse(out['issues'])

    def test_absence(self):
        self.d['blocks']=[dict(name='T1',key='f',day=0,start=480,end=555)]
        out=process(self.d,'repair')
        self.assertEqual(out['events'][0]['t'],570)
        self.assertFalse(out['issues'])

    def test_no_room(self):
        self.d.update(sizes={'S1-A1':80},caps={'R1':30,'R2':60})
        self.assertTrue(process(self.d,'repair')['issues'])

    def test_bad_times(self):
        self.d['events'][0]['t']=1300
        with self.assertRaises(ValueError):
            audit(self.d)

    def test_real_repair(self):
        d=dataset()
        r=process(d,'repair')
        self.assertEqual(len(r['before']['issues']),9)
        self.assertLess(len(r['issues']),9)
        if cp_model:
            self.assertIn('CP-SAT',r['status'])

    def test_compact(self):
        before=audit(self.d)
        self.assertLessEqual(process(self.d,'compact')['minutes'],before['minutes'])
