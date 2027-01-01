import unittest
import numpy as np
import pandas as pd
from v2.calibration import fit_rules,apply_rules,cost_summary
from v2.validate import analyze

def rows():
    records=[]
    dates=pd.date_range("2024-11-09",periods=111,freq="W-SAT")
    for fold in range(1,15):
        origin=dates[54+(fold-1)*4]
        for h in range(1,5):
            records.append(dict(fold=fold,origin=origin,timestamp=origin+pd.Timedelta(weeks=h),horizon=h,
                item_id="CA_flu",model="test",target=15.,prediction=10.,q10=9.,q90=11.,scale=3.,runtime_seconds=0.))
    return pd.DataFrame(records)

class Tests(unittest.TestCase):
    def test_calibration(self):
        r=rows(); rules=fit_rules(r)
        self.assertEqual(rules[("test","CA_flu")]["shift"],5)
        self.assertEqual(rules[("test","CA_flu")]["expansion"],0)
        result=apply_rules(r[r.fold>10],rules)
        self.assertTrue((result.prediction==15).all())
        self.assertTrue((result.q10<=result.prediction).all())
    def test_holdout_no_leak(self):
        a=rows();b=a.copy();b.loc[b.fold>10,"target"]=5000
        self.assertEqual(fit_rules(a),fit_rules(b))
    def test_expansion(self):
        a=rows();a.loc[a.fold.between(6,10),"target"]=25
        self.assertEqual(fit_rules(a)[("test","CA_flu")]["expansion"],9)
    def test_point_only(self):
        a=rows();a[["q10","q90"]]=np.nan
        self.assertIsNone(fit_rules(a)[("test","CA_flu")]["expansion"])
    def test_cost(self):
        c=cost_summary(rows())
        self.assertEqual(c[0]["mean_cost_units"],10)
    def test_analyze(self):
        a=rows();s=pd.DataFrame({"timestamp":pd.date_range("2024-11-09",periods=111,freq="W-SAT"),"item_id":"CA_flu","target":15.})
        combined,report=analyze(a,s)
        self.assertEqual(len(combined),32)
        self.assertEqual(report["summary"]["overall"]["test_calibrated"]["mae"],0)
