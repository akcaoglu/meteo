import unittest
from datetime import datetime,timedelta
from auto_forecast import make_run,TZ
from build import valid_run
class AutoTests(unittest.TestCase):
    def test_model_median_and_no_fake_observation(self):
        now=datetime(2026,12,14,6,20,tzinfo=TZ)
        def model(name,t):
            return {"model":name,"point":"cankaya","retrieved_at":now.isoformat(),"days":[{"date":(now.date()+timedelta(days=k)).isoformat(),"lead":k,"tmin":t,"tmax":t+5,"rain_mm":0} for k in range(1,8)]}
        r=make_run([model("ECMWF IFS",-4),model("NOAA GFS",0),model("DWD ICON",-2)],now)
        valid_run(r);self.assertEqual(r["days"][0]["tmin"],-2);self.assertEqual(r["days"][0]["tmin_range"],[-4,0]);self.assertIsNone(r["days"][0]["rain_probability"]);self.assertEqual(r["aprs"]["status"],"unavailable")
        self.assertIsNone(make_run([],now))
        r=make_run([model("ECMWF IFS",-4)],now);self.assertIsNone(r["days"][0]["tmin_range"])
        future=model("NOAA GFS",5);future["retrieved_at"]=(now+timedelta(hours=1)).isoformat()
        self.assertIsNone(make_run([future],now))
if __name__=="__main__":unittest.main()
