"""Derive a reusable citation rule from failed development output and test transfer."""
import json
import argparse
import csv
import time
from pathlib import Path
from compare_models import api
from model_schema import object_schema, STRING

def study(model,source):
    output=Path("results")/time.strftime("lesson-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    record=json.loads(source.read_text())
    valid={key for event in record["trace"] if event["type"]=="lookup" for key in event["evidence"]}
    if not set(record["answer"]["sources"])-valid:
        raise ValueError("Development trace has no unresolved citation")
    lesson=dict(source=str(source),reason="A generated key did not resolve in the retrieved set.",
                rule="Copy the complete source key exactly, including version and punctuation. Check membership before answering.")
    stored=output/"lesson.json"
    stored.write_text(json.dumps(lesson,indent=2))
    cases=[
        ("venue",{"minutes:rev-02":"The current venue is East Hall.","minutes:rev-01":"Previously West Hall."},"Where is the event now?","East Hall","minutes:rev-02"),
        ("shipment",{"dispatch:2026.07":"Invoice reference is P19.","receipt:2026.08":"Three boxes arrived."},"How many boxes arrived? Answer in digits.","3","receipt:2026.08")]
    with (output/"results.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["case","lesson","correct_value","correct_key","tokens","seconds"])
        for name,context,question,answer,key in cases:
            for enabled in (False,True):
                rule=json.loads(stored.read_text())["rule"] if enabled else ""
                prompt="Return a short answer and cite the source. "+rule
                messages=[dict(role="system",content=prompt),dict(role="user",content=json.dumps(dict(question=question,records=context)))]
                start=time.monotonic()
                result=api("chat",dict(model=model,stream=False,format=object_schema(dict(answer=STRING,source=STRING),["answer","source"]),
                                       options=dict(temperature=0,num_predict=120,num_ctx=4096),messages=messages))
                value=json.loads(result["message"]["content"])
                writer.writerow([name,enabled,value["answer"]==answer,value["source"]==key,result["prompt_eval_count"]+result["eval_count"],time.monotonic()-start])
                (output/f"{name}-{enabled}.json").write_text(json.dumps(dict(messages=messages,result=result,expected=[answer,key]),indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--model",required=True)
    parser.add_argument("--source",type=Path,required=True)
    args=parser.parse_args()
    study(args.model,args.source)
