import json,unittest
from Tools.dashboard import Series,decode,trace
import math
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
    def test_late_frame_after_restart(self):
        s=Series()
        for boot,seq in [(127,6),(128,0),(127,7),(128,1)]:
            s.add(json.dumps(dict(boot=boot,seq=seq,ms=1,mv=123,dropped=0)))
        self.assertEqual([r[:2] for r in s.points],[(128,0),(128,1)])
    def test_display_rollover_and_gap(self):
        s=Series()
        for i in [2**32-1,0,5]:
            s.add(json.dumps(dict(boot=1,seq=i,ms=1,mv=567,dropped=0)))
        x,y=trace(list(s.points))
        self.assertEqual(x,[2**32-1,2**32,2**32+1,2**32+5])
        self.assertTrue(math.isnan(y[2]))
if __name__=='__main__':unittest.main()
