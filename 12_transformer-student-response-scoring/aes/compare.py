"""Produce an aggregate comparison report from two completed runs."""
import argparse,json
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--transformer",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    b=json.loads(a.baseline.read_text()); t=json.loads(a.transformer.read_text())
    if (b["data_mode"]!=t["data_mode"] or b["overall"]["n"]!=t["overall"]["n"]
        or not b.get("evaluation_sha256") or b.get("evaluation_sha256")!=t.get("evaluation_sha256")):
        raise ValueError("Runs are not comparable: data mode, sample size or evaluation fingerprint differs.")
    def fmt(v):return "NA" if v is None else f"{v:.4f}"
    lines=["# Held-out score comparison",f"Data mode: `{b['data_mode']}`; N={b['overall']['n']}.",
           "The evaluation-data fingerprint matches across both runs; verify training provenance as well.",
           "", "| Metric | TF-IDF + Ridge | Transformer |","|---|---:|---:|"]
    for key in ("qwk","mae","exact_agreement","adjacent_agreement","mean_signed_error","under_score_rate","over_score_rate"):
        lines.append(f"| {key} | {fmt(b['overall'][key])} | {fmt(t['overall'][key])} |")
    lines+=["","## Subgroup metrics","Suppression thresholds and common score levels are recorded in each metrics JSON. These are descriptive comparisons, not evidence of fairness or validity."]
    for name,doc in [("TF-IDF + Ridge",b),("Transformer",t)]:
        lines+=["",f"### {name}",f"Common human score levels: {doc['fairness']['common_score_levels']}",
                "| Group | N | QWK | MAE | Signed error | Score-standardized signed error |","|---|---:|---:|---:|---:|---:|"]
        for g in doc["fairness"]["groups"]:
            group=str(g["group"]).replace("|","\\|").replace("\n"," ")
            if g["status"]!="reported":
                lines.append(f"| {group} | suppressed | — | — | — | — |")
            else:
                lines.append(f"| {group} | {g['n']} | {fmt(g['qwk'])} | {fmt(g['mae'])} | {fmt(g['mean_signed_error'])} | {fmt(g['score_standardized_signed_error'])} |")
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text("\n".join(lines)+"\n")
if __name__=="__main__":main()
