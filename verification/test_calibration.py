import unittest
from datetime import date,timedelta
from calibration import combine,errors,evaluate,cell,forecast,MODELS
D0=date(2025,1,1)
def data(n=500,noise=True):
    # Truth varies; model A is 2 too warm, B is 1 too cold, C is unbiased but noisy.
    Y={D0+timedelta(days=i):float(i%9) for i in range(n)}
    X={d:{"ECMWF IFS":y+2,"NOAA GFS":y-1,"DWD ICON":y+(3 if d.day%2 else -3)} for d,y in Y.items()}
    return X,Y
class CalibrationTests(unittest.TestCase):
    def test_bias_removed_and_noise_downweighted(self):
        X,Y=data();d=D0+timedelta(days=450);p,used=combine(errors(X,Y,d-timedelta(days=2),d),X[d])
        self.assertAlmostEqual(p,Y[d],delta=.5);self.assertLess(used["DWD ICON"]["weight"],used["ECMWF IFS"]["weight"])
    def test_no_future_errors(self):
        X,Y=data();d=D0+timedelta(days=450);upto=d-timedelta(days=7);before=errors(X,Y,upto,d)
        for i in range(0,7):Y[d-timedelta(days=i)]=99
        self.assertEqual(before,errors(X,Y,upto,d))
    def test_gate(self):
        X,Y=data();c=cell(evaluate(X,Y,1,1,D0+timedelta(days=500)));self.assertEqual(c["status"],"active");self.assertLess(c["mae"],c["median_mae"])
        self.assertEqual(cell(evaluate(X,Y,1,1,D0+timedelta(days=100)))["status"],"collecting")
    def test_fallbacks(self):
        self.assertEqual(combine({},{"ECMWF IFS":1,"NOAA GFS":2}),(None,{}))
        self.assertEqual(forecast({},None,"17130",D0,1,"tmin",{"A":1,"B":3})[:2],(2,False))
if __name__=="__main__":unittest.main()
