"""Score independently supplied claim labels outside the research agent."""
import argparse
import csv
import json
import time
from pathlib import Path
from compare_models import api
from research_agent import rows, open_index, search
from model_schema import object_schema, STRING

def evaluate(root, trials, model, followup=False):
    index = open_index(root,"plain") if followup else None
    refs=json.loads((root/"research/reference_evidence.json").read_text())
    questions={r["question_id"]:r for r in refs["questions"]}
    docs={r["document_id"]:r["text"] for r in rows(root/"documents/judgments.jsonl")}
    text={}
    for profile in ("plain","metadata"):
        for r in rows(root/"rag"/profile/"chunks.jsonl"):
            text[r["chunk_id"]]=r["text"][:1800]
    for r in rows(root/"story/documents.jsonl"):
        text[r["document_id"]+":"+r["version"]]=r["text"]
    output=trials/time.strftime("claim-review-%Y%m%d-%H%M%S")
    output.mkdir()
    with (output/"results.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["trial","claim","label","decision","source","resolved","input_tokens","output_tokens","seconds"])
        for path in sorted(trials.glob("*.json")):
            trial=json.loads(path.read_text())
            question=questions[trial["question"]]
            sources={}
            for key in trial["trace"][-1].get("source_ids",[]):
                if key in text:
                    sources[key]=text[key]
                elif ":clean_v1:" in key:
                    doc,_,span=key.split(":")
                    start,end=map(int,span.split("-"))
                    sources[key]=docs[doc][start:end]
            for i,item in enumerate(question["checked_claims"]):
                start=time.monotonic()
                packet=sources
                if followup:
                    hits=search(index,item["claim"])
                    packet={hit["id"]:hit["text"] for hit in hits}
                    for key,value in sources.items():
                        if ":clean_v1:" in key:
                            packet[key]=value
                schema=object_schema(dict(supported=dict(type="boolean"),source=STRING),["supported","source"])
                request=dict(model=model,stream=False,format=schema,options=dict(temperature=0,num_ctx=8192,num_predict=100),
                    messages=[dict(role="system",content="Is the claim supported by the supplied evidence? Cite the exact matching source ID. Return false if uncertain."),
                              dict(role="user",content=json.dumps(dict(claim=item["claim"],evidence=packet)))])
                response=api("chat",request)
                reply=json.loads(response["message"]["content"])
                resolved=reply["source"] in packet
                decision=reply["supported"] and resolved
                (output/f"{path.stem}-{i}.json").write_text(json.dumps(dict(request=request,response=response,followup=followup),indent=2))
                writer.writerow([path.stem,i,item["label"],decision,reply["source"],resolved,response["prompt_eval_count"],response["eval_count"],time.monotonic()-start])
                stream.flush()

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--trials",type=Path,required=True)
    parser.add_argument("--model",required=True)
    parser.add_argument("--followup",action="store_true")
    args=parser.parse_args()
    evaluate(args.data,args.trials,args.model,args.followup)
