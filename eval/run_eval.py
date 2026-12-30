from __future__ import annotations
import json
import statistics
from pathlib import Path
from app.config import settings
from app.retrieve.api import retrieve
from collections import defaultdict
from app.ingest.indexer import ensure_index
from langchain_core.messages import HumanMessage
from app.retrieve.rewrite import rewrite

def _query(r: dict) -> str:
    hist = [HumanMessage(content=m["content"]) for m in r.get("history", []) if m.get("role") == "user"]
    return rewrite(r["question"], hist) if hist else r["question"]

ensure_index()


def evaluate(path: str="eval/golden.jsonl",k: int=5,
             threshold: float |None=None)->dict:
    row=[json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.split()]
    threshold=settings.rerank_threshold if threshold is None else threshold

    hit,rr,details=[],[],[]
    refuse_ok=wrong=na_total=0
    corr_hit:list[float]=[]
    by_type:dict[str,dict[str,list[float]]]=defaultdict(
        lambda: {"hit":[],"rr":[],"refuse":[]}
    )

    for r in row:
        t=r["type"]
        q = _query(r)
        ranked = retrieve(q,top_n=k,threshold=threshold)
        sources = [h.source for h in ranked]

        if t=="no_answer":
            na_total += 1
            refused = not ranked
            refuse_ok += int(refused)
            wrong += int(not refused)
            by_type[t]["refuse"].append(1.0 if refused else 0.0)
            ok = None
        else :
            ok=any(s in r["gold_sources"] for s in sources)
            rank=next((i+1 for i,s in enumerate(sources) if s in r["gold_sources"]),None)
            if t=="correction":
                corr_hit.append(1.0 if ok else 0.0)
            hit.append(1.0 if ok else 0.0)
            rr.append(1.0 / rank if rank else 0.0)
            by_type[t]["hit"].append(1.0 if ok else 0.0)
            by_type[t]["rr"].append(1.0 /rank if rank else 0.0)

        details.append({"id":r["id"],"type":t,"ok":ok,"sources":sources,"query":q})

    by_type_report:dict[str,dict]={}
    for t,v in by_type.items():
        entry:dict={"n":len(v["hit"])+len(v["refuse"])}
        if v["hit"]:
            entry[f"hit@{k}"]=round(statistics.mean(v["hit"]),4)
            entry["mrr"]=round(statistics.mean(v["rr"]),4)
        if v["refuse"]:
            entry["refuse_acc"]=round(statistics.mean(v["refuse"]),4)
            entry["wrong_answer_rate"]=round(1-statistics.mean(v["refuse"]),4)
        by_type_report[t]=entry

    report ={
        "n":len(row),
        f"hit@{k}":round(statistics.mean(hit),4) if hit else None,
        "mrr":round(statistics.mean(rr),4) if rr else None,
        f"correction_hit@{k}":round(statistics.mean(corr_hit),4) if corr_hit else None,
        "refuse_acc":round(refuse_ok/na_total,4) if na_total else None,
        "wrong_answer_rate":round(wrong/na_total,4) if na_total else None,
        "threshold": threshold,
        "by_type":by_type_report
    }
    print(json.dumps(report,ensure_ascii=False,indent=2))

    out=Path(settings.report_dir) / f"report_t{threshold}_hit{report[f"hit@{k}"]}.json"
    out.write_text(json.dumps({"report":report,"details":details},
                              ensure_ascii=False,indent=2),encoding="utf-8")
    print("已写入",out)
    return report

if __name__=="__main__":
    evaluate()