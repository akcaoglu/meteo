import unittest
from datetime import date,timedelta
from build import build,summary,valid_run,calibration
def run():
    days=[]
    for k in range(1,8):
        days.append(dict(date=(date(2026,1,1)+timedelta(days=k)).isoformat(),lead=k,tmin=1,tmax=8,tmin_range=[0,2],tmax_range=[7,9],rain_probability=.8,rain_event=None,frost_probability=.2,frost_event=None,rain_mm=2,wind_kmh=10,reference=dict(name="test",tmin=3,tmax=10,rain_probability=.4,frost_probability=.6)))
    return dict(schema=1,id="2026-01-01",issued_date="2026-01-01",issued_at="2026-01-01T06:30:00+03:00",target="cankaya",status="regular",method="test",days=days)
def obs():
    return dict(schema=1,target="cankaya",date="2026-01-02",source_code="A",available_at="2026-01-03T06:30:00+03:00",temp_qc=True,rain_qc=True,wind_qc=True,hour_bins=24,max_gap_hours=1,rain_complete=True,wind_complete=True,tmin=0,tmax=9,rain_mm=3,wind_kmh=12)
class Tests(unittest.TestCase):
    def test_scores_and_denominators(self):
        x=build([run()],[obs()],"2026-01-04")["metrics"]["all"][0]
        self.assertEqual(x["tmin"]["mae"],1)
        self.assertEqual(x["tmax"]["bias"],-1)
        self.assertEqual(x["tmax"]["range_coverage"],1)
        self.assertEqual(x["rain"]["brier"],.04)
        self.assertEqual(x["rain"]["csi"],1)
        self.assertEqual(x["wind_kmh"]["mae"],2)
        self.assertEqual(x["tmin"]["paired_n"],1)
    def test_no_data_is_not_zero_error(self):
        x=build([run()],[],"2026-01-04")["metrics"]["all"][0]
        self.assertEqual(x["due"],1)
        self.assertIsNone(x["tmin"]["mae"])
    def test_future_and_wrong_station(self):
        self.assertEqual(build([run()],[obs()],"2026-01-02")["metrics"]["all"][0]["due"],0)
        o=obs();o["source_code"]="B"
        self.assertIsNone(build([run()],[o],"2026-01-04")["metrics"]["all"][0]["tmin"]["mae"])
    def test_demo_excluded(self):
        r=run();r["status"]="deneme";r["issued_at"]=None
        self.assertEqual(build([r],[obs()],"2026-01-04")["metrics"]["all"][0]["due"],0)
    def test_low_coverage_rejected(self):
        o=obs();o["hour_bins"]=8
        with self.assertRaises(AssertionError): build([run()],[o],"2026-01-04")
    def test_calibration_not_activated_on_one_sample(self):
        x=build([run()],[obs()],"2026-01-04")["metrics"]["calibration"]
        self.assertTrue(x)
        self.assertTrue(all(r["status"]!="review_candidate" for r in x))
if __name__=="__main__": unittest.main()
