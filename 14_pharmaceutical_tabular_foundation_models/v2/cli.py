"""Run from project root: python -m v2.cli --help."""
import argparse
from .data import DATASETS, fetch, prepare
from .benchmark import run

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command",required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--dataset",choices=DATASETS,required=True)
    f.add_argument("--out",required=True)
    f.add_argument("--input")
    q = sub.add_parser("prepare")
    q.add_argument("--snapshot",required=True)
    q.add_argument("--out",required=True)
    b = sub.add_parser("benchmark")
    b.add_argument("--prepared",required=True)
    b.add_argument("--out",required=True)
    b.add_argument("--foundation",choices=["tabpfn2","tabpfn3"])
    b.add_argument("--accept-research-terms",action="store_true")
    a = p.parse_args()
    if a.command=="fetch": fetch(a.dataset,a.out,a.input)
    elif a.command=="prepare": prepare(a.snapshot,a.out)
    else: run(a.prepared,a.out,a.foundation,a.accept_research_terms)

if __name__=="__main__":
    main()
