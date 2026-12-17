import unittest
import pandas as pd
from aes.data import normalize, split, synthetic, REQUIRED
from aes.metrics import scores,discretize,fairness

class CoreTests(unittest.TestCase):
    def test_agreement(self):
        self.assertAlmostEqual(scores([1,2,3,4,5,6],[1,2,3,4,5,6])["qwk"],1)
        self.assertEqual(discretize([-3,1.5,5.9,99]).tolist(),[1,2,6,6])
    def test_error_direction(self):
        r=scores([2,3],[1,4])
        self.assertEqual(r["mae"],1);self.assertEqual(r["mean_signed_error"],0)
        self.assertEqual(r["under_score_rate"],.5);self.assertEqual(r["over_score_rate"],.5)
    def test_constant_qwk(self):
        self.assertIsNone(scores([3,3],[3,3])["qwk"])
    def test_group_suppression(self):
        df=pd.DataFrame({"score":[1]*10+[2]*2,"group":["A"]*10+["B"]*2})
        r=fairness(df,[1]*12,10)
        self.assertEqual(r["groups"][1],{"group":"B","status":"suppressed (small group)"})
    def test_split_and_dedup(self):
        df=synthetic()
        duplicate=df.iloc[[0]].copy(); duplicate["essay_id"]="dup"
        norm=normalize(pd.concat([df,duplicate],ignore_index=True),{k:k for k in REQUIRED})
        self.assertEqual(norm.iloc[0].split_group,norm.iloc[-1].split_group)
        parts=split(norm)
        self.assertEqual(sum(map(len,parts.values())),len(norm))
        self.assertFalse(set(parts["train"].split_group)&set(parts["test"].split_group))
    def test_conflicting_duplicate(self):
        d=synthetic(6); extra=d.iloc[[0]].copy();extra["score"]=2
        with self.assertRaises(ValueError):
            normalize(pd.concat([d,extra]),{k:k for k in REQUIRED})
if __name__=="__main__":unittest.main()
