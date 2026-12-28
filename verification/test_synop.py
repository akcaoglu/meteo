import json,tempfile,unittest
from datetime import datetime,timedelta,timezone,date
from pathlib import Path
from synop_collect import decode,parse,day_values,store,days,load
from candidates import mosmix_days
from build import station_obs
U=timezone.utc;NOW=datetime(2026,12,28,19,tzinfo=U)
class SynopTest(unittest.TestCase):
    def test_real_reports(self):
        d=decode("11658 70605 10054 20049 39067 40097 52007 69972 71082 84250 333 20051 31003 55000 20147 70037 84840".split(),6)
        self.assertEqual((d["temp"],d["tn"],d["rain_mm"],d["rain_hours"]),(5.4,5.1,.7,12))
        d=decode("11665 70606 10057 20050 39070 40099 57009 60032 72582 84250 333 10081 84835".split(),18)
        self.assertEqual((d["tx"],d["rain_mm"],d["rain_hours"]),(8.1,3.0,12))
    def test_rain_indicators(self):
        self.assertEqual(decode("31665 70606 10057".split(),12)["rain_hours"],6)
        self.assertNotIn("rain_mm",decode("42670 70404 10063".split(),12))
        self.assertEqual(decode("12670 70404 10063 69901".split(),12)["rain_mm"],0)
        self.assertNotIn("rain_mm",decode("11670 70404 10063 6///1".split(),12))
    def test_negative_wind_and_missing(self):
        self.assertEqual(decode("11670 70499 00104 11043 21057".split(),12)["temp"],-4.3)
        self.assertIsNone(decode(["NIL"],12));self.assertIsNone(decode("11670 70404 1////".split(),12))
    def test_radiation_is_not_an_extreme(self):
        self.assertNotIn("tn",decode("11658 70605 10054 333 55000 20147".split(),6))
    def test_bulletin_station_time_and_correction(self):
        text="SMTU01 KWBC 281200\nAAXX 28124\n17130 11650 70403 10080=\n17128 NIL=\n17030 11650 70403 10010=\x03AAXX 28124\n17130 11650 70403 10082=\x03AAXX 28134\n17130 11650 70403 10090=\x03AAXX 28214\n17130 11650 70403 10090="
        f=parse(text,NOW,"NOAA");self.assertEqual(list(f),[("17130",datetime(2026,12,28,12,tzinfo=U))]);self.assertEqual(f["17130",datetime(2026,12,28,12,tzinfo=U)]["temp"],8.2)
    def reports(self,temps,tn,tx):
        s=datetime(2026,12,26,21,tzinfo=U);r={s+timedelta(hours=3*i):{"temp":v,"source":"NOAA"} for i,v in enumerate(temps)}
        r[s+timedelta(hours=9)].update(tn=tn,rain_mm=.7,rain_hours=12);r[s+timedelta(hours=21)].update(tx=tx,rain_mm=3.0,rain_hours=12);return r
    def test_day(self):
        r=self.reports([2,1,0,1,4,6,5,3],-.6,6.8);v=day_values(r,date(2026,12,27))
        self.assertEqual((v["tmin"],v["tmax"],v["rain_mm"]),(-.6,6.8,3.7))
        # Warming after midnight: the reported minimum belongs to the evening before.
        self.assertEqual(day_values(self.reports([2,3,4,5,6,7,6,5],-3,7.2),date(2026,12,27))["tmin"],2)
        del r[datetime(2026,12,27,12,tzinfo=U)];self.assertEqual(day_values(r,date(2026,12,27)),v)
        del r[datetime(2026,12,27,0,tzinfo=U)];self.assertFalse(day_values(r,date(2026,12,27))["temp_qc"])
        r[datetime(2026,12,27,18,tzinfo=U)].pop("rain_mm");r[datetime(2026,12,27,18,tzinfo=U)].pop("rain_hours")
        self.assertFalse(day_values(r,date(2026,12,27))["rain_qc"])
    def test_store_and_replacement(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);r=self.reports([2,1,0,1,4,6,5,3],-.6,6.8);found={("17130",k):v for k,v in r.items()}
            self.assertEqual(store(root,found),8);self.assertEqual(store(root,found),0)
            self.assertEqual(store(root,{k:{**v,"temp":9,"source":"DWD"} for k,v in found.items()}),0)
            self.assertEqual(days(root,NOW),1);self.assertEqual(days(root,NOW),0)
            o=station_obs("17130",root)[0];self.assertTrue(o["provisional"]);self.assertEqual(o["rain_mm"],3.7)
            p=root/"data/reference/observations/17130/2026-12-27.json";p.parent.mkdir(parents=True)
            p.write_text(json.dumps({"date":"2026-12-27","available_at":"2027-01-01T05:00:00+03:00","temp_qc":True,"tmin":0,"tmax":6}))
            o=station_obs("17130",root)[0];self.assertEqual((o["tmin"],o["provisional"],o["rain_mm"]),(0,False,3.7))
    def test_mosmix(self):
        s=datetime(2026,12,28,21,tzinfo=U);ts=[s+timedelta(hours=i) for i in range(48)]
        wet=["10.00" if t==datetime(2026,12,30,6,tzinfo=U) else "-" for t in ts]
        k="".join(f"<dwd:TimeStep>{t:%Y-%m-%dT%H:%M:%S.000Z}</dwd:TimeStep>" for t in ts)+'<dwd:Forecast dwd:elementName="TTT"> <dwd:value>'+" ".join(str(273.15+i%24) for i in range(48))+'</dwd:value></dwd:Forecast><dwd:Forecast dwd:elementName="Rd10"><dwd:value>'+" ".join(wet)+"</dwd:value>"
        d=mosmix_days(k,date(2026,12,28));self.assertEqual(len(d),2);self.assertEqual((d[0]["tmin"],d[0]["tmax"],d[0]["rain_probability"]),(0,23,.1))
if __name__=="__main__":unittest.main()
