import unittest
from studio import dataset, audit, available_rooms, assign_room


class RoomFinder(unittest.TestCase):
    def setUp(self):
        self.d=dataset()
        self.d['events']=[dict(g='S4-A1',c='CC230L',r='A',d=0,t=480,l=150,f='T1',core=True),
                          dict(g='S4-D2',c='CC230L',r='B',d=0,t=570,l=75,f='T2',core=True),
                          dict(g='Elective',c='CC230L',r='C',d=0,t=630,l=150,f='T3',core=False)]
        for e in self.d['events']:
            e.update(s=e['g'],title='Lab',move=e['core'])
        self.d['caps']={'C':50,'D':20,'E':40}
        self.d['sizes']={'S4-A1':35}
        self.d['blocks']=[dict(key='r',name='E',day=0,start=600,end=675)]

    def test_filters_and_boundaries(self):
        choices=available_rooms(self.d,0)
        self.assertEqual(choices,[dict(room='C',seats=50,verified=True,familiar=True)])
        self.d['events'][2]['t']=629
        self.assertEqual(available_rooms(self.d,0),[])
        with self.assertRaises(ValueError):
            assign_room(self.d,0,'C')

    def test_unknowns(self):
        self.d['events'][1]['d']=1
        choices=available_rooms(self.d,0)
        self.assertEqual([x['room'] for x in choices],['C','B'])
        self.assertFalse(choices[1]['verified'])
        self.d['sizes'].clear()
        self.assertFalse(any(x['verified'] for x in available_rooms(self.d,0)))

    def test_actual_assignment(self):
        d=dataset()
        before=audit(d)
        i=next(i for i,j,reason in before['issues'] if reason=='Room overlap')
        room=before['rooms'][i][0]['room']
        after=assign_room(d,i,room)
        self.assertEqual(len(after['issues']),len(before['issues'])-1)
        self.assertEqual(before['minutes'],after['minutes'])
        self.assertNotEqual(d['events'][i]['r'],room)

    def test_mixed_conflict(self):
        d=dataset()
        m=audit(d)
        i,j=next((i,j) for i,j,r in m['issues'] if r=='Section + Room overlap')
        after=assign_room(d,i,m['rooms'][i][0]['room'])
        self.assertIn([i,j,'Section overlap'],after['issues'])
