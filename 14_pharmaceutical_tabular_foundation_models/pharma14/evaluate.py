"""Paired validation/test predictions; label-free nearest-training-neighbor diagnostic."""
import time
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,log_loss,balanced_accuracy_score,confusion_matrix
from .data import FEATURES,N_BITS

def similarity(train,test):
    a=train[FEATURES[-N_BITS:]].to_numpy(dtype=float);b=test[FEATURES[-N_BITS:]].to_numpy(dtype=float)
    inter=b@a.T
    union=b.sum(1)[:,None]+a.sum(1)[None,:]-inter
    return np.divide(inter,union,out=np.zeros_like(inter),where=union>0).max(1)

def metrics(y,p):
    y=np.asarray(y);p=np.asarray(p)
    if len(y)==0:raise ValueError("Empty metric sample")
    z=(p>=.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,z,labels=[0,1]).ravel()
    return {"n":len(y),"positive":int(y.sum()),"auroc":float(roc_auc_score(y,p)) if len(set(y))==2 else None,
            "average_precision":float(average_precision_score(y,p)) if len(set(y))==2 else None,
            "brier":float(brier_score_loss(y,p)),"log_loss":float(log_loss(y,p,labels=[0,1])),
            "balanced_accuracy":float(balanced_accuracy_score(y,z)) if len(set(y))==2 else None,
            "sensitivity":float(tp/(tp+fn)) if tp+fn else None,"specificity":float(tn/(tn+fp)) if tn+fp else None,
            "confusion_matrix":[[int(tn),int(fp)],[int(fn),int(tp)]]}

def evaluate(df,models):
    train=df[df.split=="train"]; rows=[];timing={}
    for name,model in models.items():
        print("Fitting",name,flush=True)
        start=time.monotonic()
        model.fit(train[FEATURES],train.label)
        probs_pos=list(model.classes_).index(1)
        for split in ("validation","test"):
            g=df[df.split==split]
            probs=np.asarray(model.predict_proba(g[FEATURES]))[:,probs_pos]
            if not np.isfinite(probs).all() or np.any((probs<0)|(probs>1)):raise ValueError("Invalid probabilities")
            nearest=similarity(train,g)
            for row,p,s in zip(g.itertuples(),probs,nearest):
                rows.append({"model":name,"split":split,"molecule":row.molecule,"scaffold":row.scaffold,
                             "label":int(row.label),"probability":float(p),"max_train_similarity":float(s)})
        timing[name]=time.monotonic()-start
    result=pd.DataFrame(rows)
    if result.duplicated(["model","split","molecule"]).any():raise ValueError("Duplicate predictions")
    return result,timing
def summarize(rows):
    summaries=[];strata=[]
    for (name,split),g in rows.groupby(["model","split"]):
        summaries.append({"model":name,"split":split,**metrics(g.label,g.probability)})
        for label,part in g.groupby(np.where(g.max_train_similarity<.4,"lower_similarity","higher_similarity")):
            strata.append({"model":name,"split":split,"similarity_group":label,**metrics(part.label,part.probability)})
    return {"overall":summaries,"similarity_strata":strata}
