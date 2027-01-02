"""Run from project root, using the existing pharma_tabular Python."""
import argparse
from .data import retrieve,prepare
from .benchmark import run
from .verify import verify

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    f=sub.add_parser("fetch");f.add_argument("--out",required=True)
    f=sub.add_parser("prepare");f.add_argument("--snapshot",required=True);f.add_argument("--out",required=True)
    f=sub.add_parser("benchmark");f.add_argument("--prepared",required=True);f.add_argument("--out",required=True)
    f.add_argument("--foundation",action="store_true")
    f=sub.add_parser("verify");f.add_argument("--run",required=True)
    a=p.parse_args()
    if a.command=="fetch":retrieve(a.out)
    elif a.command=="prepare":prepare(a.snapshot,a.out)
    elif a.command=="benchmark":run(a.prepared,a.out,a.foundation)
    else:verify(a.run)

if __name__=="__main__":main()
