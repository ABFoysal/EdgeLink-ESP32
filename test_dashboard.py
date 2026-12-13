import json,unittest
from dashboard import Series,decode
class Tests(unittest.TestCase):
    def test_invalid(self):
        for b in (b'{}',b'[]',b'xx',b'1'*257,b'{"boot":0,"ms":0,"seq":1,"mv":5000,"dropped":0}'):
            with self.assertRaises(ValueError):decode(b)
    def test_replay(self):
        s=Series()
        for i in (1,2,2,0,3):
            s.add(json.dumps(dict(boot=1,seq=i,ms=1,mv=5,dropped=0)))
        self.assertEqual([r[1] for r in s.points],[1,2,3])
        s.add(b'{"boot":2,"ms":0,"seq":1,"mv":42,"dropped":0}')
        self.assertEqual(len(s.points),1)
if __name__=='__main__':unittest.main()
