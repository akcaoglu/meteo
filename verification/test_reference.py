import unittest
from datetime import datetime,timedelta,timezone
from reference_collect import parse_iem,daily,normalize_model,TZ
from reference_score import evaluate
class ReferenceTest(unittest.TestCase):
    def test_coverage_and_duplicates(self):
        now=datetime(2026,1,3,4,tzinfo=TZ)
        start=datetime(2026,1,2,0,tzinfo=TZ)
        lines=["station,valid,tmpc"]
        for h in range(24):
            t=(start+timedelta(hours=h,minutes=15)).astimezone(timezone.utc)
            lines.append("LTAC,"+t.strftime("%Y-%m-%d %H:%M")+","+str(h-10))
        rows=parse_iem("\n".join(lines+[lines[1]]),"LTAC",now)
        d=daily(rows,"LTAC",now)[0]
        self.assertEqual(d["count"],24);self.assertTrue(d["temp_qc"]);self.assertEqual(d["tmin"],-10)
        self.assertFalse(daily(rows[:8],"LTAC",now)[0]["temp_qc"])
    def test_conflicting_duplicate(self):
        now=datetime(2026,1,3,4,tzinfo=TZ)
        body="station,valid,tmpc\nLTAC,2026-01-02 03:00,4\nLTAC,2026-01-02 03:00,7"
        self.assertEqual(parse_iem(body,"LTAC",now),[])
    def test_models_match_only_correct_station(self):
        o={"station":"LTAC","date":"2026-01-02","temp_qc":True,"tmin":0,"tmax":10,"available_at":"2026-01-03T05:00:00+03:00"}
        r={"point":"LTAC","retrieved_at":"2026-01-01T05:00:00+03:00","model":"test","days":[{"date":"2026-01-02","lead":1,"tmin":1,"tmax":8}]}
        self.assertEqual(len(evaluate([o],[r],"2026-01-03")),2)
        self.assertEqual(evaluate([o],[{**r,"point":"LTAD"}],"2026-01-03"),[])
        self.assertEqual(evaluate([o],[r],"2026-01-02"),[])
    def test_model_timezone(self):
        now=datetime(2026,1,1,5,tzinfo=TZ)
        with self.assertRaises(ValueError):normalize_model({"timezone":"UTC"},now.date(),"test","LTAC",now)
if __name__=="__main__":unittest.main()
