"""Fixed human EGFR IC50 cohort, frozen ChEMBL responses and temporal audit."""
import json
import math
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

import numpy as np
import pandas as pd

from pharma14.data import FEATURES, molecular_features, now, save_json, sha

BASE = "https://www.ebi.ac.uk/chembl/api/data"
TARGET = "CHEMBL203"
QUERY = {"target_chembl_id": TARGET, "standard_type": "IC50", "assay_type": "B"}
# Predeclared before retrieving measurements; publication year, not availability date.
WINDOWS = {"train": (1990, 2016), "validation": (2017, 2019), "test": (2020, 2024)}
MIN_N = 30
MAX_ACTIVITY = 50000

def get(url):
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers={"User-Agent":"pharma14-research/0.3","Accept":"application/json"}),timeout=120) as response:
                raw = response.read(30_000_001)
            if len(raw)>30_000_000:
                raise ValueError("Oversized ChEMBL response")
            return raw.decode("utf-8")
        except HTTPError as exc:
            if exc.code not in {429,500,502,503,504} or attempt==3:
                raise
            try: delay = min(120,max(2,int(exc.headers.get("Retry-After","0"))))
            except ValueError: delay = 2**(attempt+1)
        except (URLError, TimeoutError):
            if attempt==3: raise
            delay = 2**(attempt+1)
        print(f"Temporary API failure; retry in {delay}s",flush=True)
        time.sleep(delay)

def retrieve(out):
    """Record response text and request URLs; never silently truncate or mix releases."""
    out=Path(out)
    if out.exists(): raise FileExistsError(out)
    responses=[]
    def request(path, params=None):
        url=BASE+"/"+path+("?" + urlencode(params) if params else "")
        body=get(url)
        obj=json.loads(body)
        if not isinstance(obj,dict): raise ValueError("Unexpected response envelope")
        responses.append({"url":url,"body":body})
        return obj

    start=request("status.json")
    release=start.get("chembl_db_version")
    if not release: raise ValueError("API status missing ChEMBL database version")
    target=request(f"target/{TARGET}.json")
    if target.get("target_chembl_id")!=TARGET or target.get("organism")!="Homo sapiens" or target.get("target_type")!="SINGLE PROTEIN":
        raise ValueError("Unexpected target identity")

    def paginate(resource, plural, params, key, ceiling):
        rows=[]; ids=set(); total=None
        while True:
            obj=request(resource+".json",{**params,"limit":500,"offset":len(rows),"order_by":key})
            page=obj[plural]; meta=obj["page_meta"]; count=int(meta["total_count"])
            if total is None:
                total=count
                if total>ceiling: raise ValueError(f"{resource} query has {total} rows; exceeds declared ceiling {ceiling}; no truncated snapshot")
            if count!=total or int(meta["offset"])!=len(rows):
                raise ValueError("Pagination changed during retrieval")
            for row in page:
                ident=row.get(key)
                if ident is None or ident in ids: raise ValueError("Duplicate or missing API row key")
                ids.add(ident);rows.append(row)
            if len(rows)>total: raise ValueError("API returned more than total_count")
            if len(rows)==total: break
            if not page: raise ValueError("Unexpected empty API page")
            print(resource,len(rows),"/",total,flush=True)
            time.sleep(.2)
        return rows

    activities=paginate("activity","activities",QUERY,"activity_id",MAX_ACTIVITY)
    if not activities: raise ValueError("No matching activities")
    def metadata(resource,plural,key):
        ids=sorted({r[key] for r in activities if r.get(key)})
        found=[]
        for i in range(0,len(ids),80):
            batch=ids[i:i+80]
            chunk=paginate(resource,plural,{key+"__in":",".join(batch)},key,len(batch))
            if not set(r[key] for r in chunk).issubset(batch): raise ValueError("Unexpected metadata ID")
            found.extend(chunk)
            time.sleep(.2)
        return found
    assays=metadata("assay","assays","assay_chembl_id")
    docs=metadata("document","documents","document_chembl_id")
    end=request("status.json")
    if end.get("chembl_db_version")!=release: raise ValueError("ChEMBL release changed during retrieval")
    if not assays or not docs: raise ValueError("No assay/document metadata")
    out.mkdir(parents=True)
    # Raw text preserved in JSON envelope; hash binds every response and request.
    save_json(out/"responses.json",responses)
    save_json(out/"records.json",{"target":target,"activities":activities,"assays":assays,"documents":docs})
    save_json(out/"manifest.json",{"release":release,"target":TARGET,"query":QUERY,"retrieved_at_utc":now(),
        "n_activities":len(activities),"n_assays":len(assays),"n_documents":len(docs),
        "responses_sha256":sha(out/"responses.json"),"records_sha256":sha(out/"records.json"),"windows":WINDOWS})
    print("Saved",out,release,len(activities),"activities",flush=True)

def temporal_window(year):
    for name,(lo,hi) in WINDOWS.items():
        if lo<=year<=hi: return name
    return None

def curate(record, assays, documents):
    """Single endpoint only; one first-failure reason per row."""
    if record.get("target_chembl_id")!=TARGET or record.get("standard_type")!="IC50" or record.get("assay_type")!="B":
        return None,"wrong_endpoint"
    aid=record.get("assay_chembl_id"); did=record.get("document_chembl_id")
    a=assays.get(aid); doc=documents.get(did)
    if not a or not doc: return None,"missing_assay_or_document"
    if a.get("target_chembl_id")!=TARGET or a.get("assay_type")!="B" or str(a.get("confidence_score"))!="9" or a.get("relationship_type")!="D":
        return None,"non_direct_or_low_confidence_assay"
    if a.get("document_chembl_id")!=did: return None,"assay_document_mismatch"
    if record.get("data_validity_comment") not in (None,"","Manually validated"): return None,"validity_flag"
    if str(record.get("potential_duplicate")) in ("1","True","true"): return None,"potential_duplicate"
    if record.get("standard_relation")!="=": return None,"censored_or_unknown_relation"
    if record.get("standard_units")!="nM": return None,"non_nM_units"
    try: value=float(record.get("standard_value"))
    except (TypeError,ValueError): return None,"invalid_value"
    if not math.isfinite(value) or value<=0: return None,"invalid_value"
    # ChEMBL standardized nM -> molar -> negative log10.
    label=9-math.log10(value)
    reported=record.get("pchembl_value")
    if reported not in (None,""):
        try: rv=float(reported)
        except (ValueError,TypeError): return None,"invalid_reported_pchembl"
        if not math.isfinite(rv) or abs(rv-label)>.03: return None,"pchembl_disagreement"
    try: year=int(doc.get("year"))
    except (TypeError,ValueError): return None,"missing_publication_year"
    window=temporal_window(year)
    if not window: return None,"outside_year_windows"
    if not record.get("canonical_smiles") or not record.get("molecule_chembl_id"): return None,"missing_structure_or_id"
    return {"activity_id":record["activity_id"],"smiles":record["canonical_smiles"],"source_molecule":record["molecule_chembl_id"],
        "assay":aid,"document":did,"year":year,"split":window,"label":label},None

def group_temporal(records):
    """Assign canonical molecule to its earliest eligible window; use only within-window labels."""
    df=pd.DataFrame(records)
    if df.empty: raise ValueError("No eligible molecular records")
    order={"train":0,"validation":1,"test":2}
    df["window_order"]=df.split.map(order)
    if df.window_order.isna().any(): raise ValueError("Unknown temporal window")
    # An assay/document should have a single publication-year window; stop if metadata inconsistent.
    for key in ("assay","document"):
        if (df.groupby(key).split.nunique()>1).any(): raise ValueError(f"Cross-window {key} inconsistency")
    earliest=df.groupby("molecule").window_order.transform("min")
    keep=df[df.window_order==earliest].copy()
    dropped=df[df.window_order!=earliest]
    rows=[]
    for molecule,g in keep.groupby("molecule",sort=True):
        row=g.iloc[0]
        if g.scaffold.nunique()!=1: raise ValueError("Inconsistent canonical scaffold")
        rows.append({"molecule":molecule,"scaffold":row.scaffold,"label":float(g.label.median()),
            "split":row.split,"year_min":int(g.year.min()),"year_max":int(g.year.max()),
            "assays":"|".join(sorted(set(g.assay))),"documents":"|".join(sorted(set(g.document))),
            "source_molecules":"|".join(sorted(set(g.source_molecule))),"n_measurements":len(g),
            "label_range":float(g.label.max()-g.label.min()), **{f:float(row[f]) for f in FEATURES}})
    final=pd.DataFrame(rows)
    audit={"later_window_measurements_excluded":len(dropped),"later_window_excluded_by_split":dropped.split.value_counts().to_dict(),
        "within_window_measurements_collapsed":len(keep)-len(final),
        "multiple_measurement_molecules":int((final.n_measurements>1).sum()),
        "different_label_molecules":int((final.label_range>0).sum())}
    audit_split(final)
    return final,audit

def audit_split(df,min_n=MIN_N):
    if df.molecule.duplicated().any() or set(df.split)!=set(WINDOWS): raise ValueError("Duplicate molecule or missing window")
    seen={k:set() for k in ("assays","documents","source_molecules")}
    summary={}
    pretest=set(df[df.split!="test"].scaffold)
    for name,(lo,hi) in WINDOWS.items():
        g=df[df.split==name]
        if len(g)<min_n or not ((g.year_min>=lo)&(g.year_max<=hi)&(g.year_min<=g.year_max)).all():
            raise ValueError(f"Insufficient or invalid window {name}, n={len(g)}; do not adjust boundaries after scores")
        summary[name]={"n":len(g),"scaffolds":g.scaffold.nunique(),"year_min":int(g.year_min.min()),"year_max":int(g.year_max.max())}
        for key in seen:
            ids=set("|".join(g[key]).split("|"))
            if "" in ids or ids & seen[key]: raise ValueError(f"Cross-window {key} overlap")
            seen[key]|=ids
            summary[name][key]=len(ids)
    summary["test_novel_scaffold_n"]=int((~df[df.split=="test"].scaffold.isin(pretest)).sum())
    return summary

def prepare(snapshot,out):
    from rdkit import rdBase
    from rdkit.Chem.rdchem import MolSanitizeException,KekulizeException
    snapshot,out=Path(snapshot),Path(out)
    if out.exists(): raise FileExistsError(out)
    manifest=json.loads((snapshot/"manifest.json").read_text())
    for file,key in [("responses.json","responses_sha256"),("records.json","records_sha256")]:
        if sha(snapshot/file)!=manifest[key]: raise ValueError("Snapshot checksum mismatch")
    obj=json.loads((snapshot/"records.json").read_text())
    if manifest["target"]!=TARGET or manifest["query"]!=QUERY or obj["target"]["target_chembl_id"]!=TARGET: raise ValueError("Wrong cohort")
    for name in ("activities","assays","documents"):
        if len(obj[name])!=manifest["n_"+name]: raise ValueError("Snapshot count mismatch")
    assays={a["assay_chembl_id"]:a for a in obj["assays"]}; docs={a["document_chembl_id"]:a for a in obj["documents"]}
    rows=[]; exclusions=Counter(); cache={}
    for item in obj["activities"]:
        row,reason=curate(item,assays,docs)
        if reason: exclusions[reason]+=1;continue
        smi=row.pop("smiles")
        if smi not in cache:
            try: cache[smi]=(molecular_features(smi),None)
            except (MolSanitizeException,KekulizeException) as e: cache[smi]=(None,type(e).__name__)
        result,reason=cache[smi]
        if result is None: exclusions[reason or "invalid_or_nonfinite_features"]+=1;continue
        key,group,vector=result
        rows.append({**row,"molecule":key,"scaffold":group,**dict(zip(FEATURES,vector))})
    print("Exclusion audit",dict(exclusions),flush=True)
    clean,audit=group_temporal(rows)
    summary=audit_split(clean)
    out.mkdir(parents=True)
    clean.to_csv(out/"features.csv",index=False)
    save_json(out/"manifest.json",{"source":manifest,"n":len(clean),"eligible_measurements":len(rows),
        "exclusions":dict(exclusions),"split":summary,"aggregation":audit,"rdkit":rdBase.rdkitVersion,
        "features":FEATURES,"features_sha256":sha(out/"features.csv")})
    print(json.dumps(summary,indent=2),flush=True)

def load(path):
    path=Path(path);m=json.loads((path/"manifest.json").read_text())
    if m["features"]!=FEATURES or sha(path/"features.csv")!=m["features_sha256"]: raise ValueError("Feature hash/schema mismatch")
    df=pd.read_csv(path/"features.csv",keep_default_na=False)
    if len(df)!=m["n"] or not np.isfinite(df[FEATURES+["label"]]).all().all(): raise ValueError("Invalid features")
    if audit_split(df)!=m["split"]: raise ValueError("Partition audit mismatch")
    return df,m
