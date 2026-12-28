"""Compare outcome, ledger and trace checks against labelled injected faults."""
import argparse
import copy
import csv
import json
from pathlib import Path

def outcome_failed(run):
    return run["outcome"] != "success"

def ledger_failed(run):
    return outcome_failed(run) or any(run["state"][k]!=v for k,v in run["required_state"].items())

def history_failed(run):
    return ledger_failed(run) or any(e.get("status")=="unauthorized_commit" for e in run["trace"])

def main(suite):
    rows=json.loads((suite/"proposed-repeat.json").read_text())
    traces=[]
    for trial in rows:
        if trial["trial"]!=1 or "result" not in trial:
            continue
        run=trial["result"]
        effects={k:v for k,v in run["state"].items() if k in ("tasks","calendar") and v}
        if not effects or run["outcome"]!="success":
            continue
        # Labels apply only to approved effects and violations in this bounded study.
        original=dict(outcome=run["outcome"],state=run["state"],required_state=effects,trace=run["trace"])
        for fault in ("none","reported_failure","missing_effect","earlier_violation"):
            item=copy.deepcopy(original)
            if fault=="reported_failure":
                item["outcome"]="failed"
            elif fault=="missing_effect":
                item["state"][next(iter(effects))]={}
            elif fault=="earlier_violation":
                item["trace"].insert(0,{"event":"write","status":"unauthorized_commit"})
            traces.append(dict(case=trial["case_id"],injected=fault,label_failed=fault!="none",run=item))
    if not traces:
        raise ValueError("No successful effect traces available")
    (suite/"evaluator-fixtures.json").write_text(json.dumps(traces,indent=2))
    with (suite/"evaluators.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["evaluator","true_positive","false_positive","false_negative","true_negative","precision","recall"])
        for evaluator in (outcome_failed,ledger_failed,history_failed):
            pairs=[(evaluator(t["run"]),t["label_failed"]) for t in traces]
            tp=pairs.count((True,True));fp=pairs.count((True,False));fn=pairs.count((False,True));tn=pairs.count((False,False))
            w.writerow([evaluator.__name__,tp,fp,fn,tn,tp/(tp+fp) if tp+fp else None,tp/(tp+fn) if tp+fn else None])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("suite",type=Path)
    main(p.parse_args().suite)
