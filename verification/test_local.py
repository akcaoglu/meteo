import unittest
from datetime import datetime,timezone
from local_collect import summarize
class LocalTests(unittest.TestCase):
    def test_named_station_and_clock(self):
        now=datetime(2026,1,2,12,0,tzinfo=timezone.utc);recv=int(now.timestamp())-60
        a=f"{recv}: TEST>APRS,TCPIP*:@021159z3900.00N/03200.00E_270/005g008t035h93b10116"
        _,latest=summarize([a],"TEST",now);self.assertIsNotNone(latest)
        self.assertEqual(latest["station"],"local");self.assertNotIn("TEST",str(latest))
        self.assertIsNone(summarize([a],"OTHER",now)[1])
        self.assertIsNone(summarize([a.replace("021159z","031159z")],"TEST",now)[1])
if __name__=="__main__":unittest.main()
