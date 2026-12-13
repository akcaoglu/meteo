import unittest
from datetime import datetime,timedelta
from adaptive import TZ,gate,apply,key
class AdaptiveTests(unittest.TestCase):
    def samples(self,n=100):
        start=datetime(2026,1,1,6,tzinfo=TZ)
        return [{"date":(start+timedelta(days=i+1)).date().isoformat(),"issue":start+timedelta(days=i),"available":start+timedelta(days=i+2),"values":{"A":8,"B":10,"C":12},"actual":8} for i in range(n)]
    def test_learning_and_fallback(self):
        rows=self.samples();now=rows[-1]["available"]+timedelta(days=1)
        x=gate(rows,("A","B","C"),now);self.assertEqual(x["status"],"active");self.assertLess(x["candidate_mae"],x["baseline_mae"])
        state={"cells":{key("cankaya",1,"tmin",("A","B","C")):x}}
        self.assertTrue(apply(state,"cankaya",1,"tmin",rows[0]["values"])[1])
        self.assertEqual(apply(state,"LTAC",1,"tmin",rows[0]["values"]),(10,False))
        self.assertEqual(apply(state,"cankaya",1,"tmax",rows[0]["values"]),(10,False))
    def test_no_leakage(self):
        rows=self.samples();now=rows[20]["issue"]
        self.assertEqual(gate(rows,("A","B","C"),now)["status"],"collecting")
    def test_no_gain(self):
        rows=self.samples()
        for r in rows:r["actual"]=10
        self.assertEqual(gate(rows,("A","B","C"),rows[-1]["available"]+timedelta(days=1))["status"],"baseline")
if __name__=="__main__":unittest.main()
