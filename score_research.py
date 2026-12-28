"""Evaluator-only audit. Mechanical anchor coverage is distinct from legal support."""
import argparse
import csv
import json
import re
from pathlib import Path
from research_agent import rows

def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))

def main(root, trials):
    references=json.loads((root/"research/reference_evidence.json").read_text())
    labels={r["evidence_id"]:r for r in references["evidence"]}
    questions={q["question_id"]:q for q in references["questions"]}
    passages={}
    for profile in ("plain","metadata"):
        for row in rows(root/"rag"/profile/"chunks.jsonl"):
            passages[row["chunk_id"]]=row["text"][:1800]
    for row in rows(root/"story/documents.jsonl"):
        passages[row["document_id"]+":"+row["version"]]=row["text"]
    with (trials/"anchor-audit.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["trial","question","findings","exact_supplied_citations","required_reference_spans","matched_reference_spans","matched_ids"])
        for filename in sorted(trials.glob("*.json")):
            run=json.loads(filename.read_text())
            final=run["trace"][-1]
            required={eid for finding in questions[run["question"]]["required_findings"] for eid in finding["evidence_ids"]}
            included=set(final.get("source_ids",[]))
            observed=[normalize(passages[i]) for i in included if i in passages]
            matched=sorted(e for e in required if any(normalize(labels[e]["text"]) in text for text in observed))
            findings=final.get("answer",{}).get("findings",[])
            resolved=sum(isinstance(f,dict) and isinstance(f.get("source_id"),str) and f["source_id"] in included for f in findings)
            writer.writerow([filename.name,run["question"],len(findings),resolved,len(required),len(matched)," ".join(matched)])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("trials",type=Path)
    a=p.parse_args()
    main(a.data,a.trials)
