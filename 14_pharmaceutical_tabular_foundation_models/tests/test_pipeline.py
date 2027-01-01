import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import pandas as pd
from pharma14.data import FEATURES,assign_split,check_split,deduplicate,fetch,load_features,sha,save_json,molecular_features
from pharma14.models import baselines
from pharma14.evaluate import metrics,evaluate,summarize,similarity

def fixture():
    rng=np.random.default_rng(42)
    n=100
    v=np.column_stack([rng.normal(size=(n,12)),rng.integers(0,2,size=(n,256))])
    d=pd.DataFrame(v,columns=FEATURES)
    d["molecule"]=["mol"+str(i) for i in range(n)]
    d["scaffold"]=["group"+str(i//2) for i in range(n)]
    d["label"]=np.arange(n)%2
    return d

class Tests(unittest.TestCase):
    def test_duplicates(self):
        r=[{"molecule":"a","label":0},{"molecule":"a","label":1},
           {"molecule":"b","label":1},{"molecule":"b","label":1}]
        d,a=deduplicate(r)
        self.assertEqual(d.molecule.tolist(),["b"])
        self.assertEqual(a["conflicting_rows"],2)
        self.assertEqual(a["duplicate_consistent_rows"],1)
    def test_scaffolds(self):
        f=fixture();d=assign_split(f);check_split(d)
        self.assertTrue(d.split.equals(assign_split(f).split))
        self.assertTrue((d.groupby("scaffold").split.nunique()==1).all())
    def test_overlap_rejected(self):
        d=assign_split(fixture());d.loc[1,"split"]="test" if d.loc[0,"split"]!="test" else "train"
        with self.assertRaises(ValueError):check_split(d)
    def test_metrics(self):
        m=metrics([0,1],[.1,.9])
        self.assertEqual(m["auroc"],1.0);self.assertAlmostEqual(m["brier"],.01)
        self.assertIsNone(metrics([0,0],[.1,.2])["auroc"])
    def test_similarity(self):
        f=fixture()
        np.testing.assert_allclose(similarity(f,f.iloc[:3]),[1,1,1])
    def test_integrated_baseline(self):
        d=assign_split(fixture());p,t=evaluate(d,{"logistic":baselines()["logistic"]})
        self.assertEqual(len(p),len(d[d.split!="train"]))
        self.assertEqual(len(summarize(p)["overall"]),2)
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);data=p/"manual.tab"
            pd.DataFrame({"Drug_ID":[str(i) for i in range(648)],"Drug":["CC"]*648,"Y":[0,1]*324}).to_csv(data,sep="\t",index=False)
            fetch(p/"snap",data)
            manifest=json.loads((p/"snap/manifest.json").read_text())
            self.assertEqual(manifest["raw_sha256"],sha(p/"snap/raw.tab"))
    def test_mirror_snapshot(self):
        from unittest.mock import patch, MagicMock
        from pharma14.data import MIRROR_URL, MIRROR_DATASET, load_raw_snapshot
        body=pd.DataFrame({"SMILES":["CC"]*655,"Y":[0,1]*327+[1]}).to_csv(index=False).encode()
        with tempfile.TemporaryDirectory() as d:
            response=MagicMock();response.__enter__.return_value.read.return_value=body
            with patch("pharma14.data.urlopen",return_value=response):
                fetch(Path(d)/"snap",mirror=True)
            p=Path(d)/"snap";m=json.loads((p/"manifest.json").read_text())
            self.assertEqual(m["source_url"],MIRROR_URL)
            self.assertEqual(m["dataset"],MIRROR_DATASET)
            self.assertEqual(len(load_raw_snapshot(p)[0]),655)
            self.assertEqual(m["n"],655)
            self.assertEqual(m["source_csv_sha256"],sha(p/"source.csv"))
            self.assertEqual(m["raw_sha256"],sha(p/"raw.tab"))
            (p/"source.csv").write_text("tampered")
            with self.assertRaises(ValueError):load_raw_snapshot(p)
    def test_mirror_wrong_count_rejected(self):
        from unittest.mock import patch,MagicMock
        body=pd.DataFrame({"SMILES":["CC"]*648,"Y":[0,1]*324}).to_csv(index=False).encode()
        with tempfile.TemporaryDirectory() as d:
            response=MagicMock();response.__enter__.return_value.read.return_value=body
            with patch("pharma14.data.urlopen",return_value=response):
                with self.assertRaisesRegex(ValueError,"expected=655"):
                    fetch(Path(d)/"snap",mirror=True)
            self.assertFalse((Path(d)/"snap").exists())
    def test_feature_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=assign_split(fixture());f.to_csv(p/"features.csv",index=False)
            save_json(p/"manifest.json",{"features_sha256":sha(p/"features.csv"),"feature_columns":FEATURES,"n":len(f)})
            self.assertEqual(len(load_features(p)[0]),len(f))
            (p/"features.csv").write_text("tampered")
            with self.assertRaises(ValueError):load_features(p)
    @unittest.skipUnless(importlib.util.find_spec("rdkit"),"RDKit not installed in test environment")
    def test_rdkit_featurization(self):
        a=molecular_features("Cc1ccccc1");b=molecular_features("CCc1ccccc1")
        self.assertEqual(a[1],b[1]);self.assertEqual(len(a[2]),len(FEATURES))
        self.assertEqual(molecular_features("CCO")[1],"__ACYCLIC__")
        self.assertIsNone(molecular_features("not-a-smiles"))
