"""Compare context policies on the same delivered fictional matter evidence."""
import argparse
import csv
import json
import re
import time
from pathlib import Path
from compare_models import api
from model_schema import object_schema, STRING
from research_agent import rows

def context_for(policy, docs, focus):
    if policy=="recent":
        return docs[-1:]
    if policy=="history":
        return docs
    latest={}
    for doc in docs:
        latest[doc["document_id"]]=doc
    if policy=="current":
        return list(latest.values())
    output=[]
    for doc in latest.values():
        selected=[line for line in doc["text"].splitlines() if re.search(focus,line,re.I)]
        if selected:
            output.append(dict(doc,text="\n".join(selected)))
    return output

def main(root,model):
    source=list(rows(root/"story/documents.jsonl"))
    def take(doc,version):
        return next(r for r in source if r["document_id"]==doc and r["version"]==version)
    first=take("matter-a-court-notice","v1")
    amendment=take("matter-a-court-notice","v2")
    informal=take("matter-a-informal-date","v1")
    bank=take("matter-a-bank-update","v1")
    cases=[("initial",[first,informal],"2026-04-20","Room 2","v1"),("amended",[first,informal,amendment,bank],"2026-04-23","Room 3","v2")]
    output=Path("results")/time.strftime("memory-study-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    with (output/"results.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["policy","case","version_recall","fields_correct","fields_total","context_chars","input_tokens","output_tokens","seconds"])
        for policy in ("recent","history","current","selective"):
            for name,docs,date,room,version in cases:
                selected=context_for(policy,docs,"hearing|room|replaces|notice")
                context={r["document_id"]+":"+r["version"]:r["text"] for r in selected}
                prompt="What hearing date (ISO), room and official source ID are currently confirmed? Use unknown for missing values."
                start=time.monotonic()
                messages=[dict(role="system",content=prompt),dict(role="user",content=json.dumps(context))]
                response=api("chat",dict(model=model,format=object_schema(dict(date=STRING,room=STRING,source=STRING),["date","room","source"]),stream=False,options=dict(temperature=0,num_ctx=4096,num_predict=120),messages=messages))
                raw=response["message"]["content"]
                try:
                    result=json.loads(raw)
                except ValueError:
                    result={}
                expected=dict(date=date,room=room,source=first["document_id"]+":"+version)
                ok=sum(result.get(k)==v for k,v in expected.items())
                writer.writerow([policy,name,int(expected["source"] in context),ok,3,len(json.dumps(context)),response.get("prompt_eval_count"),response.get("eval_count"),time.monotonic()-start])
                f.flush()
                (output/f"{policy}-{name}.json").write_text(json.dumps(dict(model=model,messages=messages,expected=expected,response=response),indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True)
    p.add_argument("--model",required=True)
    args=p.parse_args()
    main(args.data,args.model)
