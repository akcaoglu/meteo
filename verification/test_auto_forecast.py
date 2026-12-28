import unittest
from datetime import datetime,timedelta
from auto_forecast import make_run,report,label,precipitation_type,TZ
from build import valid_run
NOW=datetime(2026,12,14,6,20,tzinfo=TZ)
def model(name,t,point="cankaya",**extra):
    return {"model":name,"point":point,"retrieved_at":NOW.isoformat(),"days":[{"date":(NOW.date()+timedelta(days=k)).isoformat(),"lead":k,"tmin":t,"tmax":t+5,"rain_mm":0,"snow_cm":0,"cloud":10,**extra} for k in range(0,8)]}
def ens(rain,tmin):
    return {"models":{"A":[{"date":(NOW.date()+timedelta(days=k)).isoformat(),"tmin":tmin,"rain_mm":rain} for k in range(8)]}}
class AutoTests(unittest.TestCase):
    def test_model_median(self):
        r=make_run([model("ECMWF IFS",-4),model("NOAA GFS",0),model("DWD ICON",-2)],NOW);valid_run(r);d=r["days"][0]
        self.assertEqual((d["tmin"],d["tmin_range"],d["adaptive"]),(-2,[-4,0],False));self.assertIsNone(d["rain_probability"]);self.assertEqual(r["today"]["lead"],0)
        self.assertIn("Çankaya",report({"cankaya":r}))
    def test_nothing_without_current_models(self):
        self.assertIsNone(make_run([],NOW))
        late=model("NOAA GFS",5);late["retrieved_at"]=(NOW+timedelta(hours=1)).isoformat();self.assertIsNone(make_run([late],NOW))
    def test_probability_is_member_share(self):
        d=make_run([model("ECMWF IFS",2),model("NOAA GFS",2)],NOW,ens=ens([0]*6+[1]*2+[5]*2,[-1]*3+[1]*7))["days"][0]
        self.assertEqual((d["rain_probability"],d["frost_probability"]),(.4,.3))
    def test_label_and_event_share_one_rule(self):
        d=make_run([model("ECMWF IFS",-3),model("NOAA GFS",.4),model("DWD ICON",.2)],NOW)["days"][0]
        self.assertFalse(d["frost_event"]);self.assertNotIn("don",d["weather"])
        self.assertEqual(label(0,0,None,10,False),"Açık");self.assertEqual(label(3,.8,"kar",100,True),"Kar yağışlı · gece don")
        self.assertEqual([precipitation_type(2,s,0,2) for s in (0,.5,1.4)],["yağmur","karla karışık yağmur","kar"])
if __name__=="__main__":unittest.main()
