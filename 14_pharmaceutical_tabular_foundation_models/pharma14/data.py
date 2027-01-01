"""Frozen Harvard Dataverse data source, molecular standardization, group-safe split."""
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

SOURCE_URL="https://dataverse.harvard.edu/api/access/datafile/4259588"
SOURCE_DOI="10.7910/DVN/21LKWG"
MIRROR_REVISION="78955e93ddb84b5797bfa066d12ff85337d5c484"
MIRROR_URL=f"https://huggingface.co/datasets/scikit-fingerprints/TDC_herg/resolve/{MIRROR_REVISION}/tdc_herg.csv"
EXPECTED_ROWS=648
MIRROR_EXPECTED_ROWS=655
MIRROR_DATASET="TDC_hERG_scikit_fingerprints_655"
SEED=42
N_BITS=256
DESCRIPTORS=("molwt","logp","tpsa","hbd","hba","rotatable","rings","aromatic_rings","heavy_atoms","fraction_csp3","formal_charge","heteroatoms")
FEATURES=list(DESCRIPTORS)+[f"fp_{i:03d}" for i in range(N_BITS)]
def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def save_json(path,d):Path(path).write_text(json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+"\n")
def parse_raw(path,expected_rows=EXPECTED_ROWS):
    df=pd.read_csv(path,sep="\t",dtype={"Drug_ID":str})
    if not {"Drug_ID","Drug","Y"}.issubset(df.columns):
        raise ValueError(f"Expected TDC Drug_ID, Drug, Y columns; got {list(df.columns)}")
    if len(df)!=expected_rows: raise ValueError(f"Expected {expected_rows} rows, got {len(df)}; investigate source")
    if df.Y.isna().any() or not set(df.Y).issubset({0,1}):raise ValueError("Nonbinary or missing label")
    return df
def fetch(out,input_path=None,mirror=False):
    out=Path(out)
    if out.exists():raise FileExistsError(out)
    if input_path and mirror:raise ValueError("Choose either original local tab or mirror")
    source_url=MIRROR_URL if mirror else SOURCE_URL
    if input_path:
        body=Path(input_path).read_bytes()
        method="user_supplied_TDC_original_tab"
    else:
        with urlopen(Request(source_url,headers={"User-Agent":"pharma14-research/0.1"}),timeout=120) as response:
            body=response.read(10_000_001)
        method="scikit_fingerprints_pinned_csv_mirror" if mirror else "dataverse_api"
    if len(body)>10_000_000 or not body:raise ValueError("Empty/oversized download")
    mirror_body=None
    if mirror:
        import io
        mirror_body=body
        csv=pd.read_csv(io.BytesIO(body))
        if list(csv.columns)!=["SMILES","Y"] or len(csv)!=MIRROR_EXPECTED_ROWS or csv.SMILES.isna().any() or csv.Y.isna().any() or not set(csv.Y).issubset({0,1}):
            raise ValueError(f"Unexpected mirror schema, count or labels: columns={list(csv.columns)}, rows={len(csv)}, expected={MIRROR_EXPECTED_ROWS}")
        # ID is generated only to match the ingestion schema; it is not a chemical feature.
        tab=pd.DataFrame({"Drug_ID":[f"mirror_row_{i+1}" for i in range(len(csv))],"Drug":csv.SMILES,"Y":csv.Y})
        body=tab.to_csv(sep="\t",index=False).encode("utf-8")
    # Validate before creating a durable snapshot.
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/"raw.tab";file.write_bytes(body);df=parse_raw(file,MIRROR_EXPECTED_ROWS if mirror else EXPECTED_ROWS)
    out.mkdir(parents=True);(out/"raw.tab").write_bytes(body)
    manifest={"dataset":MIRROR_DATASET if mirror else "TDC_hERG_Wang","source_url":source_url,"dataset_doi":SOURCE_DOI,
           "method":method,"retrieved_at_utc":now(),"n":len(df),"label_counts":{str(k):int(v) for k,v in df.Y.value_counts().items()},"exact_structure_label_duplicate_rows":int(df.duplicated(["Drug","Y"]).sum()),"raw_sha256":sha(out/"raw.tab")}
    if mirror:
        (out/"source.csv").write_bytes(mirror_body)
        manifest.update({"source_csv_sha256":sha(out/"source.csv"),"mirror_revision":MIRROR_REVISION,
                         "normalization":"SMILES to Drug; Y unchanged; generated row identifiers; no rows removed",
                         "source_difference":"Pinned CSV has 655 rows versus 648 reported for Dataverse/TDC; record-level equivalence not established"})
    save_json(out/"manifest.json",manifest)
    print("Saved",out,"rows",len(df),"SHA256",sha(out/"raw.tab"),flush=True)
def molecular_features(smiles):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Lipinski, rdMolDescriptors, rdFingerprintGenerator
    from rdkit.Chem.MolStandardize import rdMolStandardize
    from rdkit.Chem.Scaffolds import MurckoScaffold
    if not isinstance(smiles,str) or not smiles.strip():return None
    mol=Chem.MolFromSmiles(smiles)
    if mol is None:return None
    mol=rdMolStandardize.FragmentParent(mol)
    mol=rdMolStandardize.Uncharger().uncharge(mol)
    # Canonical tautomer + non-isomeric key conservatively groups stereoisomers.
    mol=rdMolStandardize.TautomerEnumerator().Canonicalize(mol)
    key=Chem.MolToSmiles(mol,isomericSmiles=False)
    mol=Chem.MolFromSmiles(key)
    if mol is None:return None
    scaffold=MurckoScaffold.MurckoScaffoldSmiles(mol=mol,includeChirality=False) or "__ACYCLIC__"
    desc=[Descriptors.MolWt(mol),Descriptors.MolLogP(mol),rdMolDescriptors.CalcTPSA(mol),
          Lipinski.NumHDonors(mol),Lipinski.NumHAcceptors(mol),Lipinski.NumRotatableBonds(mol),
          Lipinski.RingCount(mol),Lipinski.NumAromaticRings(mol),mol.GetNumHeavyAtoms(),
          rdMolDescriptors.CalcFractionCSP3(mol),Chem.GetFormalCharge(mol),Lipinski.NumHeteroatoms(mol)]
    fp=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=N_BITS).GetFingerprintAsNumPy(mol)
    v=np.r_[desc,fp].astype(float)
    if not np.isfinite(v).all():return None
    return key,scaffold,v
def deduplicate(records):
    """Do not resolve conflicting outcomes by majority vote."""
    records=pd.DataFrame(records)
    if records.empty:raise ValueError("No valid molecules")
    counts=records.groupby("molecule").label.nunique()
    conflicts=set(counts[counts>1].index)
    kept=records[~records.molecule.isin(conflicts)].drop_duplicates("molecule").sort_values("molecule").reset_index(drop=True)
    return kept,{"conflicting_molecules":len(conflicts),"conflicting_rows":int(records.molecule.isin(conflicts).sum()),
                 "duplicate_consistent_rows":int(len(records)-records.molecule.isin(conflicts).sum()-len(kept))}
def assign_split(df):
    if df.molecule.duplicated().any():raise ValueError("Duplicate molecules")
    sg=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
    folds=list(sg.split(df,df.label,groups=df.scaffold))
    out=df.reset_index(drop=True).copy();out["split"]="train"
    out.loc[folds[0][1],"split"]="test"
    out.loc[folds[1][1],"split"]="validation"
    check_split(out)
    return out
def check_split(df):
    if set(df.split)!={"train","validation","test"} or df.molecule.duplicated().any():raise ValueError("Invalid split/molecule keys")
    if (df.groupby("scaffold").split.nunique()>1).any():raise ValueError("Scaffold overlap")
    for k,g in df.groupby("split"):
        if set(g.label)!={0,1}:raise ValueError(f"{k} has only one class; stop without tuning split on score")
def load_raw_snapshot(snapshot):
    snapshot=Path(snapshot)
    manifest=json.loads((snapshot/"manifest.json").read_text())
    if manifest["raw_sha256"]!=sha(snapshot/"raw.tab"):raise ValueError("Raw snapshot mismatch")
    if manifest["dataset"]==MIRROR_DATASET:
        expected=MIRROR_EXPECTED_ROWS
        if (manifest.get("method")!="scikit_fingerprints_pinned_csv_mirror" or manifest.get("mirror_revision")!=MIRROR_REVISION
            or manifest.get("source_url")!=MIRROR_URL or manifest.get("source_csv_sha256")!=sha(snapshot/"source.csv")):
            raise ValueError("Mirror provenance/checksum mismatch")
    elif manifest["dataset"]=="TDC_hERG_Wang" and manifest.get("method") in {"dataverse_api","user_supplied_TDC_original_tab"}:
        expected=EXPECTED_ROWS
    else:raise ValueError("Unknown source dataset or method")
    df=parse_raw(snapshot/"raw.tab",expected)
    if manifest["n"]!=len(df):raise ValueError("Manifest row count mismatch")
    return df,manifest

def prepare(snapshot,out):
    from rdkit import rdBase
    out=Path(out)
    if out.exists():raise FileExistsError(out)
    df,manifest=load_raw_snapshot(snapshot);rows=[];invalid=0
    for smi,label in zip(df.Drug,df.Y):
        res=molecular_features(smi)
        if res is None:invalid+=1;continue
        key,scaf,v=res
        rows.append({"molecule":key,"scaffold":scaf,"label":int(label),**dict(zip(FEATURES,v))})
    clean,audit=deduplicate(rows);clean=assign_split(clean)
    summary={k:{"n":len(g),"positive":int(g.label.sum()),"scaffolds":int(g.scaffold.nunique())} for k,g in clean.groupby("split")}
    out.mkdir(parents=True);clean.to_csv(out/"features.csv",index=False)
    save_json(out/"manifest.json",{"source":manifest,"features_sha256":sha(out/"features.csv"),"rdkit":rdBase.rdkitVersion,
            "seed":SEED,"feature_columns":FEATURES,"n":len(clean),"invalid":invalid,**audit,"split":summary})
    print(json.dumps(summary,indent=2),flush=True)
def load_features(path):
    path=Path(path);m=json.loads((path/"manifest.json").read_text())
    if sha(path/"features.csv")!=m["features_sha256"] or m["feature_columns"]!=FEATURES:raise ValueError("Feature checksum/schema mismatch")
    df=pd.read_csv(path/"features.csv")
    if len(df)!=m["n"] or not np.isfinite(df[FEATURES]).all().all():raise ValueError("Invalid features")
    check_split(df)
    return df,m
