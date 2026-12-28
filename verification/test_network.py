import tempfile,unittest
from pathlib import Path
from unittest import mock
import network_collect
from datetime import datetime,timedelta,timezone
from quality import despike
from network_collect import parse_meteostat,parse_ghcnh,merge,summarize,parse_awc_raw
class NetworkTests(unittest.TestCase):
    def test_lone_spike_removed_front_kept(self):
        t=datetime(2026,12,7,4,tzinfo=timezone.utc);h=lambda v:[(t+timedelta(hours=i),x) for i,x in enumerate(v)]
        self.assertEqual([v for _,v in despike(h([-3.2,-3.0,19.1,-.7,-.7]))],[-3.2,-3.0,-.7,-.7])
        front=h([14,13,5,4,3]);self.assertEqual(despike(front),front)
    def test_real_only(self):
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        s="time,temp,temp_source,rhum,rhum_source\n2026-12-14 00:00:00,2,metar,80,era5\n2026-12-14 01:00:00,3,metno_forecast,82,ghcnh"
        r=parse_meteostat(s,now)
        self.assertEqual(r[0]["values"],{"temp":2});self.assertEqual(r[1]["values"],{"rhum":82})
        self.assertFalse(summarize(r,"17130",now)[0]["temp_qc"])
    def test_awc_station(self):
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        r=parse_awc_raw([{"icaoId":"LTAC","obsTime":now.timestamp()-60,"temp":2,"wspd":4,"dewp":0}],now,"LTAC")
        self.assertEqual(r[0]["values"]["wspd"],7.41)
        self.assertEqual(parse_awc_raw([{"icaoId":"LTAC","obsTime":now.timestamp()-60,"temp":2}],now,"LTAD"),[])
    def test_real_meteostat_header(self):
        # Header copied from data.meteostat.net on 2026-12-28.
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        s="year,month,day,hour,temp,temp_source,rhum,rhum_source\n2026,12,14,3,2.4,ghcnh,80,metno_forecast\n2026,12,14,4,2.0,dwd_mosmix,80,ghcnh"
        r=parse_meteostat(s,now);self.assertEqual(r[0]["time"],"2026-12-14T03:00:00+00:00");self.assertEqual([x["values"] for x in r],[{"temp":2.4},{"rhum":80}])
    def test_ghcnh_quality_and_units(self):
        now=datetime(2026,12,15,12,tzinfo=timezone.utc)
        s="STATION|DATE|temperature|temperature_Quality_Code|wind_speed|wind_speed_Quality_Code\nTUM00017130|2026-12-14T12:00:00|3.5||2.0|\nTUM00017130|2026-12-14T13:00:00|40|L|2.0|1"
        r=parse_ghcnh(s,now);self.assertEqual(r[0]["values"],{"temp":3.5,"wspd":7.2});self.assertNotIn("temp",r[1]["values"])
    def test_daily_reports_are_written(self):
        line="TUM00017130202612TMIN"+"".join(f"{10:5d}  S" for _ in range(20))+"-9999   "*11
        with tempfile.TemporaryDirectory() as d,mock.patch.object(network_collect,"ROOT",Path(d)),mock.patch.object(network_collect,"download",return_value=line.encode()):
            n=network_collect.ghcnd({"wmo":"17130","id":"17130"},datetime(2026,12,28,6,tzinfo=network_collect.TZ))
            self.assertEqual(n,20);self.assertTrue((Path(d)/"data/network/daily_reports/17130.json").exists())
if __name__=="__main__":unittest.main()
