import unittest
from datetime import datetime,timezone
from live_collect import parse_awc,select,observed_condition
class LiveTests(unittest.TestCase):
    def test_actual_time_and_units(self):
        now=datetime(2026,12,13,17,0,tzinfo=timezone.utc)
        a={"icaoId":"LTAC","obsTime":now.timestamp()-600,"temp":1,"dewp":0,"wspd":5,"clouds":[{"cover":"BKN"}]}
        r=parse_awc([a],now)[0]
        self.assertEqual(r["temperature_c"],1);self.assertEqual(r["wind_kmh"],9.3);self.assertEqual(r["condition"],"Çok bulutlu")
        self.assertEqual(parse_awc([{**a,"obsTime":now.timestamp()-5460},{**a,"obsTime":now.timestamp()+1},{**a,"temp":None}],now),[])
        self.assertEqual(select([r,{**r,"temperature_c":2}]),[])
        self.assertIsNone(observed_condition(None,set()))
if __name__=="__main__":unittest.main()
