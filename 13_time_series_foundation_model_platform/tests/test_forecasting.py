"""Synthetic fixtures are tests, not reported research results."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from forecasting13.data import prepare, snapshot_cdc, load_cdc, snapshot_fda
from forecasting13.models import baseline, naive_quantiles
from forecasting13.backtest import windows, evaluate, metrics
from forecasting13.cli import main

def fixture():
    return pd.DataFrame([{"jurisdiction":s,"weekendingdate":str(d.date()),
        "totalconfflunewadm":str(10+i+(s=="NY")*8)}
        for s in ("CA","NY") for i,d in enumerate(pd.date_range("2024-11-02",periods=80,freq="W-SAT"))])

def panel():
    return prepare(fixture(),("CA","NY"),("flu",))[0]

class Tests(unittest.TestCase):
    def test_prepare(self):
        x,a=prepare(fixture(),("CA","NY"),("flu",))
        self.assertEqual(len(x),160)
        self.assertEqual(a["weeks"],80)
        self.assertEqual(a["series"],2)
    def test_missing(self):
        with self.assertRaisesRegex(ValueError,"Missing"):
            prepare(fixture().drop(index=30),("CA","NY"),("flu",))
    def test_duplicate(self):
        x=fixture()
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            prepare(pd.concat([x,x.iloc[:1]]),("CA","NY"),("flu",))
    def test_windows(self):
        dates=sorted(panel().timestamp.unique())
        plan=windows(dates)
        self.assertEqual(len(plan),4)
        self.assertEqual(len(set(d for _,future in plan for d in future)),16)
        self.assertTrue(all(o<future[0] for o,future in plan))
        with self.assertRaises(ValueError): windows(dates[:55])
    def test_baselines(self):
        y=np.arange(70.)
        np.testing.assert_array_equal(baseline(y,4,"naive"),[69]*4)
        np.testing.assert_array_equal(baseline(y,4,"seasonal_naive"),[18,19,20,21])
        self.assertEqual(len(baseline(y,4,"ridge")),4)
        q=naive_quantiles(y,4)
        self.assertTrue((q[:,0]<=q[:,1]).all() and (q[:,1]<=q[:,2]).all())
    def test_no_lookahead(self):
        x=panel(); origin=windows(sorted(x.timestamp.unique()))[0][0]
        a=evaluate(x)
        x.loc[x.timestamp>origin,"target"]+=10000
        b=evaluate(x)
        np.testing.assert_allclose(a[a.fold==1].prediction,b[b.fold==1].prediction)
        self.assertEqual(len(a),4*4*2*3)
    def test_foundation_contract(self):
        class Fake:
            def predict(self,context,horizon):
                future=pd.date_range(context.timestamp.max()+pd.Timedelta(days=7),periods=horizon,freq="W-SAT")
                return pd.DataFrame([{"item_id":k,"timestamp":t,"q10":0.,"q50":1.,"q90":2.}
                    for k in context.item_id.unique() for t in future])
        x=evaluate(panel(),foundation={"stub":Fake()})
        self.assertEqual(len(x[x.model=="stub"]),32)
    def test_metrics(self):
        x=pd.DataFrame({"target":[2.,3.],"prediction":[3.,1.],"scale":[2.,2.],
                        "q10":[1.,0.],"q90":[4.,2.],"runtime_seconds":[.1,.2]})
        m=metrics(x)
        self.assertEqual(m["mae"],1.5)
        self.assertEqual(m["bias"],-.5)
        self.assertEqual(m["mase"],.75)
        self.assertEqual(m["coverage_80"],.5)
        x["scale"]=None
        self.assertIsNone(metrics(x)["mase"])
    def test_snapshot_and_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"src";out=Path(d)/"run"
            with patch("forecasting13.data.get_json",return_value=fixture().to_dict("records")):
                snapshot_cdc(src)
            main(["benchmark","--snapshot",str(src),"--out",str(out),"--states","CA","NY","--targets","flu"])
            m=json.loads((out/"metrics.json").read_text())
            self.assertEqual(m["metrics"]["overall"]["naive"]["n"],32)
            (src/"raw.json").write_text("[]")
            with self.assertRaisesRegex(ValueError,"checksum"): load_cdc(src)
    def test_fda_pagination(self):
        page=lambda rows: {"meta":{"results":{"total":3}},"results":rows}
        with tempfile.TemporaryDirectory() as d:
            with patch("forecasting13.data.get_json",side_effect=[page([{"id":1},{"id":2}]),page([{"id":3}])]):
                snapshot_fda(Path(d)/"fda")
            self.assertEqual(json.loads((Path(d)/"fda/manifest.json").read_text())["rows"],3)

if __name__=="__main__": unittest.main()
