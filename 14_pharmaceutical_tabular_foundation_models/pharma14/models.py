"""Fixed comparators and optional explicitly pinned TabPFN checkpoint."""
from pathlib import Path
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .data import sha

CHECKPOINTS={
    "tabpfn2":("Prior-Labs/TabPFN-v2-clf","tabpfn-v2-classifier-v2_default.ckpt"),
    "tabpfn3":("Prior-Labs/tabpfn_3","tabpfn-v3-classifier-v3_20260417_binary.ckpt"),
}
def baselines():
    return {
      "prevalence":DummyClassifier(strategy="prior"),
      "logistic":make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,random_state=42)),
      "random_forest":RandomForestClassifier(n_estimators=300,min_samples_leaf=2,random_state=42,n_jobs=2),
      "hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=150,max_leaf_nodes=15,min_samples_leaf=10,random_state=42),
    }
def foundation(name,revision=None,accept_research_terms=False):
    if name=="tabpfn3" and not accept_research_terms:
        raise ValueError("Read the noncommercial TabPFN-3 license and explicitly use --accept-research-terms for personal research only")
    from huggingface_hub import hf_hub_download,model_info
    from tabpfn import TabPFNClassifier
    repo,file=CHECKPOINTS[name]
    revision=revision or model_info(repo).sha
    if not revision:raise ValueError("Missing checkpoint revision")
    print("Downloading/loading",repo,revision,flush=True)
    path=Path(hf_hub_download(repo_id=repo,filename=file,revision=revision))
    model=TabPFNClassifier(model_path=path,device="cpu",n_estimators=4,random_state=42)
    return model,{"repo":repo,"file":file,"revision":revision,"sha256":sha(path),"device":"cpu","n_estimators":4}
