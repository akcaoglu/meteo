import unittest
from datetime import datetime,timezone
from aprs_weather import decode,read_series,pressure_trend
NOW=datetime(2026,1,2,12,0,tzinfo=timezone.utc)
def packet(hour=11,minute=55,stamp="021155z",wx="_270/005g008t035r000p059P058h00b10116"):
    recv=int(NOW.replace(hour=hour,minute=minute).timestamp())
    return f"{recv}: TEST>APRS,TCPIP*:@{stamp}3900.00N/03200.00E{wx} test"
class AprsTest(unittest.TestCase):
    def test_units(self):
        x=decode(packet(),NOW);self.assertTrue(x["time_ok"]);self.assertAlmostEqual(x["temp_c"],1.667,3);self.assertEqual(x["humidity"],100);self.assertEqual(x["pressure_hpa"],1011.6);self.assertAlmostEqual(x["rain_24h_mm"],14.986,3)
    def test_future_clock_and_missing(self):
        x=decode(packet(stamp="071155z",wx="_.../...g...t...h..b....."),NOW)
        self.assertFalse(x["time_ok"]);self.assertIsNone(x["temp_c"]);self.assertIsNone(x["humidity"])
    def test_duplicate_and_future_receive(self):
        self.assertEqual(len(read_series([packet(),packet(),packet(hour=12,minute=1)],NOW)),1)
    def test_trend(self):
        a=read_series([packet(hour=10,minute=55,stamp="021055z",wx="_270/005g008t040b10100"),packet()],NOW)
        self.assertEqual(pressure_trend(a,1,NOW)["hpa"],1.6)
        self.assertIsNone(pressure_trend(a,3,NOW))
    def test_invalid_clock_context_only(self):
        a=read_series([packet(hour=10,minute=55,stamp="021255z",wx="_270/005g008t040b10100"),packet(stamp="021355z")],NOW)
        self.assertIsNone(pressure_trend(a,1,NOW))
        self.assertEqual(pressure_trend(a,1,NOW,False)["basis"],"received_at")
if __name__=="__main__":unittest.main()
