import random,unittest
from unittest import mock
from datetime import date,timedelta
from calibration import DEFAULT,frost,frost_chance,frost_rows
from contest import CANDIDATES,temperature,verdict
D0=date(2025,1,1)
def series(f,n=180):return [{D0+timedelta(days=i):f(i) for i in range(n)}]
class ContestTests(unittest.TestCase):
    def test_clear_gain_switches(self):
        r=random.Random(1);old=series(lambda i:1+r.random());new=[{d:v-.1 for d,v in old[0].items()}]
        self.assertTrue(verdict(old,new,"temperature")["switch"])
    def test_noise_does_not_switch(self):
        r=random.Random(2);wins=sum(verdict(series(lambda i:r.random()),series(lambda i:r.random()),"temperature")["switch"] for _ in range(40))
        self.assertLessEqual(wins,6)
    def test_few_days_or_tiny_gain_change_nothing(self):
        self.assertEqual(verdict(series(lambda i:1,50),series(lambda i:.1,50),"temperature")["reason"],"too few days")
        self.assertEqual(verdict(series(lambda i:1),series(lambda i:.995),"temperature")["reason"],"gain too small")
    @mock.patch("contest.CANDIDATES",CANDIDATES[:2]+CANDIDATES[4:5])
    def test_confirmation_days_do_not_pick_the_candidate(self):
        # Changing only the latest 180 days may change the verdict, never the candidate.
        r=random.Random(3);today=D0+timedelta(days=420);days=[D0+timedelta(days=i) for i in range(420)]
        Y={f:{d:5+r.gauss(0,3) for d in days} for f in("tmin","tmax")}
        X={(k,f):{d:{m:Y[f][d]+b+r.gauss(0,s) for m,b,s in(("ECMWF IFS",1,1),("NOAA GFS",-2,2),("DWD ICON",0,1.5))} for d in days} for k in range(1,8) for f in("tmin","tmax")}
        _,a=temperature(X,Y,1,today,DEFAULT)
        for key in X:
            for d in days[-180:]:X[key][d]={m:v+r.gauss(0,4) for m,v in X[key][d].items()}
        _,b=temperature(X,Y,1,today,DEFAULT);self.assertEqual(a["candidate"],b["candidate"])
    def test_frost_chance(self):
        e=[-1,0,1]*30
        self.assertIsNone(frost_chance(0,e[:30]));self.assertLess(frost_chance(5,e),.01);self.assertGreater(frost_chance(-5,e),.99)
        self.assertAlmostEqual(frost_chance(.5,e),1/3,delta=.01)
    def test_frost_uses_only_known_errors(self):
        rows=[(D0+timedelta(days=i),0 if i<100 else 50,0,0,1.0,0) for i in range(110)];Y={r[0]:1 for r in rows}
        last=frost_rows(rows,Y,1,8,D0)[-1];self.assertLess(last[2],.02)
    def test_forecast_falls_back_to_ensemble(self):
        self.assertEqual(frost({},"17130",1,-3,[-1],.4),(.4,"ensemble"))
        s={"methods":{"17130":{"frost":"errors"}},"cells":{"17130|1|tmin":{"status":"active","error_quantiles":[-1,0,1]*30}}}
        self.assertEqual(frost(s,"17130",1,-5,[-1],.4)[1],"errors");self.assertGreater(frost(s,"17130",1,-5,[-1],.4)[0],.98)
if __name__=="__main__":unittest.main()
