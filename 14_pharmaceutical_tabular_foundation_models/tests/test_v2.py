import unittest
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from pharma14.data import FEATURES, save_json, sha
from v2.data import parse, split, collapse, collect_features, SEEDS
from v2.benchmark import conformal_radius, group_bootstrap, run

class V2Tests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(123)
        self.df = pd.DataFrame(rng.normal(size=(120,len(FEATURES))),columns=FEATURES)
        self.df["molecule"] = [f"m{i}" for i in range(120)]
        self.df["scaffold"] = [f"g{i//4}" for i in range(120)]
        self.df["label"] = np.tile([0,1],60)
    def test_schema(self):
        self.assertEqual(len(parse(b"SMILES,Y\nC,0\nCC,1\n","classification")),2)
        with self.assertRaises(ValueError):
            parse(b"SMILES,Y\nC,2\nCC,1\n","classification")
    def test_splits(self):
        for task in ("classification","regression"):
            for seed in SEEDS:
                parts = split(self.df,task,seed)
                self.assertEqual(sum(map(len,parts.values())),len(self.df))
                self.assertTrue(set(parts["train"].scaffold).isdisjoint(parts["test"].scaffold))
                self.assertTrue(set(parts["validation"].scaffold).isdisjoint(parts["test"].scaffold))
    def test_duplicates(self):
        duplicate = self.df.iloc[[0]].copy()
        duplicate["label"] = 1
        df = pd.concat([self.df,duplicate])
        self.assertEqual(len(collapse(df,"classification")[0]),119)
        reg,_ = collapse(df,"regression")
        self.assertEqual(reg.loc[reg.molecule=="m0","label"].iloc[0],.5)
    def test_chemistry_exclusion(self):
        from unittest.mock import patch
        class MockChemistryError(Exception):
            pass
        raw = pd.DataFrame({"SMILES": ["C", "bad", "missing"], "Y": [0, 1, 0]})
        good = ("C", "__ACYCLIC__", np.zeros(len(FEATURES)))
        with patch("v2.data.molecular_features", side_effect=[good, MockChemistryError(), None]):
            rows, audit = collect_features(raw, "classification", (MockChemistryError,))
        self.assertEqual(len(rows), 1)
        self.assertEqual(audit["invalid_by_reason"], {"MockChemistryError": 1, "invalid_or_nonfinite_features": 1})
        self.assertEqual(audit["invalid_by_class"], {"0": 1, "1": 1})
        with patch("v2.data.molecular_features", side_effect=RuntimeError("unexpected")):
            with self.assertRaises(RuntimeError):
                collect_features(raw, "classification", (MockChemistryError,))
    def test_calibration_and_bootstrap(self):
        self.assertEqual(conformal_radius(np.arange(10),np.zeros(10)),9)
        b = group_bootstrap(self.df.label,self.df.label,self.df.scaffold,"classification",42)
        self.assertEqual(b["ci95"],[1.,1.])
    def test_end_to_end_classical(self):
        import contextlib, io
        for task,dataset in [("classification","dili"),("regression","caco2")]:
            with tempfile.TemporaryDirectory() as temp:
                folder = Path(temp)/"prepared";folder.mkdir()
                df = self.df.copy()
                if task=="regression": df.label = np.linspace(-7,-4,len(df))
                df.to_csv(folder/"features.csv",index=False)
                save_json(folder/"manifest.json",{"source":{"dataset":dataset,"task":task},"n":len(df),
                    "features":FEATURES,"features_sha256":sha(folder/"features.csv")})
                output = Path(temp)/"run"
                with contextlib.redirect_stdout(io.StringIO()):
                    run(folder,output)
                pred = pd.read_csv(output/"predictions.csv")
                self.assertEqual(pred.model.nunique(),4)
                self.assertEqual(pred.seed.nunique(),3)
                self.assertTrue((pred.groupby(["seed","molecule"]).model.nunique()==4).all())
                self.assertTrue((output/"metrics.json").exists())

if __name__=="__main__":
    unittest.main()
