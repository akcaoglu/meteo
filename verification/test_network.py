import unittest
from datetime import datetime,timezone
from network_collect import parse_meteostat,parse_isd,merge,summarize
class NetworkTests(unittest.TestCase):
    def test_real_only(self):
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        s="time,temp,temp_source,rhum,rhum_source\n2026-12-14 00:00:00,2,metar,80,era5\n2026-12-14 01:00:00,3,metno_forecast,82,ghcnh"
        r=parse_meteostat(s,now)
        self.assertEqual(r[0]["values"],{"temp":2});self.assertEqual(r[1]["values"],{"rhum":82})
        self.assertFalse(summarize(r,"17130",now)[0]["temp_qc"])
    def test_noaa_quality(self):
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        r=parse_isd('DATE,TMP,DEW,WND,SLP\n2026-12-14T12:00:00,"+0020,1","+0000,2","090,1,N,0050,1","10130,1"',now)
        self.assertEqual(r[0]["values"]["temp"],2);self.assertNotIn("dwpt",r[0]["values"]);self.assertEqual(r[0]["values"]["wspd"],18)
if __name__=="__main__":unittest.main()
