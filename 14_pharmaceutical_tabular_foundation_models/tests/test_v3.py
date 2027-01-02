import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit,parse_qs

import numpy as np
import pandas as pd
from pharma14.data import FEATURES,save_json,sha
from v3.data import TARGET,QUERY,curate,group_temporal,audit_split,retrieve
from v3.benchmark import run
from v3.verify import verify

def activity(**changes):
    return {"activity_id":1,"target_chembl_id":TARGET,"standard_type":"IC50","assay_type":"B",
        "assay_chembl_id":"A","document_chembl_id":"D","standard_relation":"=","standard_units":"nM",
        "standard_value":"100","pchembl_value":"7","canonical_smiles":"CC","molecule_chembl_id":"M",
        "potential_duplicate":0,"data_validity_comment":None,**changes}
ASSAYS={"A":{"assay_chembl_id":"A","target_chembl_id":TARGET,"assay_type":"B","confidence_score":9,"relationship_type":"D","document_chembl_id":"D"}}
DOCS={"D":{"document_chembl_id":"D","year":2018}}
TARGET_OBJ={"target_chembl_id":TARGET,"organism":"Homo sapiens","target_type":"SINGLE PROTEIN"}

class Tests(unittest.TestCase):
    def test_curation(self):
        row,reason=curate(activity(),ASSAYS,DOCS)
        self.assertIsNone(reason);self.assertEqual(row["label"],7);self.assertEqual(row["split"],"validation")
        for changed,why in [({"standard_relation":">"},"censored_or_unknown_relation"),
            ({"standard_units":"uM"},"non_nM_units"),({"standard_value":"0"},"invalid_value"),
            ({"pchembl_value":"5"},"pchembl_disagreement"),({"potential_duplicate":1},"potential_duplicate")]:
            self.assertEqual(curate(activity(**changed),ASSAYS,DOCS)[1],why)
        self.assertEqual(curate(activity(),ASSAYS,{"D":{"year":2025}})[1],"outside_year_windows")

    def sample(self):
        rng=np.random.default_rng(42);rows=[]
        for k,(split,year) in enumerate([("train",2010),("validation",2018),("test",2022)]):
            for i in range(35):
                rows.append({"molecule":f"m{k}-{i}","source_molecule":f"SM{k}-{i}","scaffold":f"g{k}-{i//5}",
                    "split":split,"year":year,"assay":f"a{k}-{i//5}","document":f"d{k}-{i//5}",
                    "label":float(i)/10,**dict(zip(FEATURES,rng.normal(size=len(FEATURES))))})
        return rows
    def test_no_future_labels(self):
        rows=self.sample()
        late=rows[70].copy();late["molecule"]=rows[0]["molecule"];late["scaffold"]=rows[0]["scaffold"];late["source_molecule"]=rows[0]["source_molecule"];late["label"]=1000
        clean,audit=group_temporal(rows+[late])
        self.assertEqual(audit["later_window_measurements_excluded"],1)
        self.assertEqual(float(clean.loc[clean.molecule==rows[0]["molecule"],"label"].iloc[0]),0)
        self.assertEqual(audit_split(clean)["test_novel_scaffold_n"],35)
    def test_assay_leakage_stops(self):
        rows=self.sample();rows[-1]["assay"]=rows[0]["assay"]
        with self.assertRaises(ValueError):group_temporal(rows)
    def test_snapshot_mock(self):
        def get(url):
            path=urlsplit(url).path
            if path.endswith("status.json"):obj={"chembl_db_version":"MOCK"}
            elif "/target/" in path:obj=TARGET_OBJ
            else:
                if path.endswith("activity.json"):key,rows="activities",[activity()]
                elif path.endswith("assay.json"):key,rows="assays",list(ASSAYS.values())
                else:key,rows="documents",list(DOCS.values())
                obj={key:rows,"page_meta":{"total_count":len(rows),"offset":0}}
            return json.dumps(obj)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"snap"
            with patch("v3.data.get",side_effect=get),patch("v3.data.time.sleep"):
                retrieve(out)
            m=json.loads((out/"manifest.json").read_text())
            self.assertEqual(m["n_activities"],1)
            self.assertEqual(m["responses_sha256"],sha(out/"responses.json"))
    def test_classical_end_to_end(self):
        df,audit=group_temporal(self.sample())
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"prepared";p.mkdir()
            df.to_csv(p/"features.csv",index=False)
            save_json(p/"manifest.json",{"features":FEATURES,"features_sha256":sha(p/"features.csv"),"n":len(df),"split":audit_split(df)})
            dest=Path(tmp)/"run"
            with contextlib.redirect_stdout(io.StringIO()):run(p,dest)
            m=json.loads((dest/"metrics.json").read_text());self.assertEqual(len(m["models"]),4)
            self.assertEqual(m["models"]["ridge"]["novel_scaffold"]["n"],35)
            preds=pd.read_csv(dest/"predictions.csv");self.assertEqual(len(preds),4*70)
            self.assertEqual(m["predictions_sha256"],sha(dest/"predictions.csv"))
            with contextlib.redirect_stdout(io.StringIO()):verify(dest)
            (dest/"predictions.csv").write_text("tampered")
            with self.assertRaises(ValueError):verify(dest)

if __name__=="__main__":unittest.main()
