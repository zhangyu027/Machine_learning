"""Synthetic unit tests for diagnostic mechanics only; not essay-scoring evidence."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from aes.metrics import scores
from v3.validate import (matrix, metrics, paired_bootstrap, features, differential,
                         overlap_check, external_frame, verify_v2, fingerprint, report,
                         fit_linguistic, check_frame)

def fixture(n=60):
    return pd.DataFrame({"essay_id":[str(i) for i in range(n)],"text":[f"An example because of reason {i}." for i in range(n)],
                         "score":np.tile(np.arange(1,7),n//6),"prompt":["P"]*n,
                         "group":np.repeat(["Yes","No"],n//2),"split_group":[str(i) for i in range(n)]})

class ValidationTests(unittest.TestCase):
    def test_metrics_parity(self):
        y=np.array([1,2,3,4,5,6]); p=np.array([2,2,2,4,5,4])
        expected=scores(y,p)
        for k,v in metrics(matrix(y,p)).items():self.assertAlmostEqual(v,expected[k])
        self.assertIsNone(metrics(matrix([2,2],[2,2]))["qwk"])
    def test_paired_identical_models(self):
        df=fixture(); y=df.score.to_numpy(); p=np.clip(y+1,1,6)
        result=paired_bootstrap(y,{"tfidf":p,"bert":p},df.split_group,100,42)
        for v in result["difference_vs_tfidf"]["bert"].values():
            self.assertEqual((v["estimate"],v["lower"],v["upper"]),(0.,0.,0.))
        self.assertEqual(result,paired_bootstrap(y,{"tfidf":p,"bert":p},df.split_group,100,42))
    def test_cluster_guard(self):
        df=fixture(); y=df.score.to_numpy()
        self.assertNotIn("intervals",paired_bootstrap(y,{"tfidf":y,"bert":y},["only"]*len(y),100,42))
    def test_overlap_exact_text(self):
        df=fixture(); other=df.copy(); other.essay_id="x"+other.essay_id
        other.text="  "+other.text.str.upper()+" "
        with self.assertRaisesRegex(ValueError,"overlap"):overlap_check({"train":df,"external":other})
    def test_features_finite_and_model(self):
        self.assertTrue(np.isfinite(features(["","...","Because reasons. For example, facts."])).all())
        df=fixture(); model=fit_linguistic(df)
        self.assertEqual(len(model.predict(features(df.text))),len(df))
    def test_conditional_gap_and_support(self):
        df=fixture(120); y=df.score.to_numpy()
        p=np.where(df.group=="Yes",np.minimum(y+1,6),y)
        result=differential(df,{"bert":p},10)
        self.assertEqual(result["supported_cells"],6)
        self.assertAlmostEqual(result["yes_minus_no_equal_weight_residual_gap"]["bert"],5/6)
        self.assertEqual(differential(df,{"bert":p},11)["supported_cells"],0)
    def test_external_release_guard(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"x.csv"; df=fixture().rename(columns={"text":"full_text","score":"holistic_essay_score","prompt":"prompt_name","group":"ell_status"})
            df["competition_set"]="train"; df.to_csv(f,index=False)
            with self.assertRaisesRegex(ValueError,"test release"):external_frame(f)
            df["competition_set"]="test"; df=pd.concat([df,df]); df.to_csv(f,index=False)
            self.assertEqual(len(external_frame(f)),60)
    def test_fingerprint_and_metric_guard(self):
        df=fixture(); y=df.score.to_numpy()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ref.json"; ref={"data_mode":"REAL_USER_SUPPLIED","evaluation_sha256":fingerprint(df),"overall":scores(y,y)}
            p.write_text(json.dumps(ref))
            verify_v2(df,{"tfidf":y,"bert":y},p,p)
            with self.assertRaisesRegex(ValueError,"metric mismatch"):verify_v2(df,{"tfidf":y,"bert":np.minimum(y+1,6)},p,p)
            ref["evaluation_sha256"]="bad"; p.write_text(json.dumps(ref))
            with self.assertRaisesRegex(ValueError,"fingerprint"):verify_v2(df,{"tfidf":y,"bert":y},p,p)
    def test_report_suppresses_small_groups_and_exports_no_text(self):
        df=fixture(); df.loc[0,"group"]="small"; y=df.score.to_numpy()
        r=report(df,{"tfidf":y,"bert":y,"linguistic":y},np.full(len(y),10),100,42,30,5,512)
        self.assertNotIn("small",r["ell"])
        self.assertNotIn("An example",json.dumps(r,allow_nan=False))
        self.assertEqual(r["overall"]["point"]["bert"]["qwk"],1.)
    def test_bad_rubric_rejected(self):
        df=fixture(); df.loc[0,"score"]=7
        with self.assertRaisesRegex(ValueError,"rubric"):check_frame(df)

if __name__=="__main__":unittest.main()
