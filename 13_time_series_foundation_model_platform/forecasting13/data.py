"""Immutable public source snapshots; strict, inspectable series construction."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import numpy as np
import pandas as pd

CDC_URL = "https://data.cdc.gov/resource/rhwp-grxi.json"
FDA_URL = "https://api.fda.gov/drug/shortages.json"
TARGETS = {"flu":"totalconfflunewadm", "covid":"totalconfc19newadm", "rsv":"totalconfrsvnewadm"}
DEFAULT_STATES = ("CA","NY","TX","FL")
LIMIT = 50000

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def get_json(url, params):
    # No secret in logged URLs; optional API token deliberately omitted.
    url = url + "?" + urlencode(params)
    with urlopen(Request(url, headers={"User-Agent":"forecast13-research/0.1", "Accept":"application/json"}), timeout=90) as r:
        body = r.read()
    return json.loads(body)

def save_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n")

def snapshot_cdc(out):
    out = Path(out)
    if out.exists(): raise FileExistsError(out)
    query = {"$limit":LIMIT}
    raw = get_json(CDC_URL, query)
    if not isinstance(raw,list) or not raw or len(raw)>=LIMIT:
        raise ValueError("Empty/unexpected/truncated CDC response; inspect endpoint and pagination")
    out.mkdir(parents=True, exist_ok=False)
    save_json(out/"raw.json", raw)
    save_json(out/"manifest.json", {"source":"CDC_NHSN_HISTORICAL_INITIAL_RELEASE", "url":CDC_URL,
              "query":query, "retrieved_at_utc":now(), "rows":len(raw), "raw_sha256":sha(out/"raw.json")})
    print("CDC snapshot:",out,"rows:",len(raw),"SHA256:",sha(out/"raw.json"),flush=True)
    print("Columns:",sorted(set().union(*(r.keys() for r in raw))),flush=True)

def snapshot_fda(out):
    """Collect complete current snapshot. Not a historical panel or demand label."""
    out = Path(out)
    if out.exists(): raise FileExistsError(out)
    pages=[]; total=None; skip=0
    while total is None or skip<total:
        p=get_json(FDA_URL,{"limit":1000,"skip":skip})
        found=int(p["meta"]["results"]["total"])
        rows=p["results"]
        if total is None: total=found
        if found!=total or not rows or not isinstance(rows,list): raise ValueError("FDA page changed or invalid; retry later")
        pages.append(p); skip+=len(rows)
        if skip>total: raise ValueError("Unexpected pagination")
    out.mkdir(parents=True,exist_ok=False)
    save_json(out/"raw_pages.json",pages)
    save_json(out/"manifest.json",{"source":"OPENFDA_DRUG_SHORTAGES_SNAPSHOT","url":FDA_URL,
             "retrieved_at_utc":now(),"rows":total,"raw_sha256":sha(out/"raw_pages.json"),
             "warning":"Record count is not unique drugs, prevalence, demand, or historical time series; updates may revise records."})
    print("FDA snapshot:",out,"records:",total,flush=True)

def load_cdc(snapshot):
    p=Path(snapshot)
    manifest=json.loads((p/"manifest.json").read_text())
    if manifest["source"]!="CDC_NHSN_HISTORICAL_INITIAL_RELEASE" or manifest["raw_sha256"]!=sha(p/"raw.json"):
        raise ValueError("Source or raw snapshot checksum mismatch")
    raw=json.loads((p/"raw.json").read_text())
    if len(raw)!=manifest["rows"]: raise ValueError("Row count mismatch")
    return pd.DataFrame(raw),manifest

def prepare(raw, states=DEFAULT_STATES, targets=("flu","covid","rsv")):
    # Use documented API field names. No silent substitution, aggregation or interpolation.
    required={"jurisdiction","weekendingdate"} | {TARGETS[t] for t in targets}
    if missing:=required-set(raw.columns):
        raise ValueError(f"Missing CDC fields {sorted(missing)}; observed {sorted(raw.columns)}")
    x=raw.loc[raw.jurisdiction.astype(str).str.upper().isin(states)].copy()
    x["jurisdiction"]=x.jurisdiction.astype(str).str.upper()
    missing=set(states)-set(x.jurisdiction)
    if missing: raise ValueError(f"Unknown jurisdictions {sorted(missing)}; observed {sorted(raw.jurisdiction.dropna().astype(str).unique())}")
    x["timestamp"]=pd.to_datetime(x.weekendingdate,errors="raise").dt.normalize()
    if x.timestamp.isna().any() or (x.timestamp.dt.dayofweek!=5).any():
        raise ValueError("Expected Saturday week-end dates")
    if x.duplicated(["jurisdiction","timestamp"]).any(): raise ValueError("Duplicate jurisdiction/week")
    rows=[]
    for state in states:
        ss=x[x.jurisdiction==state]
        for t in targets:
            values=pd.to_numeric(ss[TARGETS[t]],errors="coerce")
            if (values.dropna()<0).any(): raise ValueError("Negative admissions count")
            rows.append(pd.DataFrame({"item_id":state+"_"+t,"timestamp":ss.timestamp.values,"target":values.values}))
    long=pd.concat(rows,ignore_index=True)
    # Common date range, with explicit exclusion of edge dates; internal gaps fail closed.
    begins=[]; ends=[]
    for k,g in long.groupby("item_id"):
        valid=g[g.target.notna()]
        if valid.empty: raise ValueError(f"No observed values: {k}")
        begins.append(valid.timestamp.min());ends.append(valid.timestamp.max())
    start=max(begins);end=min(ends)
    if start>end: raise ValueError("No common observed period")
    grid=pd.date_range(start,end,freq="W-SAT")
    trimmed=long[long.timestamp.between(start,end)].sort_values(["item_id","timestamp"]).reset_index(drop=True)
    for k,g in trimmed.groupby("item_id"):
        if not pd.DatetimeIndex(g.timestamp).equals(grid) or not np.isfinite(g.target).all():
            raise ValueError(f"Missing or non-finite week within common period: {k}; inspect rather than impute")
    if trimmed.item_id.nunique()!=len(states)*len(targets): raise ValueError("Missing series")
    return trimmed,{"start":str(start.date()),"end":str(end.date()),"weeks":len(grid),"series":trimmed.item_id.nunique(),
                    "edge_rows_excluded":int(len(long)-len(trimmed)),"states":list(states),"targets":list(targets)}
