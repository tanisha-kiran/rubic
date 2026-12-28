"""Bounded instruction optimization with distinct development and frozen cases."""
import argparse
import csv
import json
import time
from pathlib import Path
from compare_models import api
from model_schema import object_schema,STRING

BASE="Answer the question from the evidence. Return the answer and source ID."
MANUAL=BASE+" Prefer the current authoritative source. Check exceptions and retain qualifications."
DEV=[
    ("D1","Letter A: estimate 60. Final certificate B: 52. Later hearsay C: 67. What certified amount is established? Return digits only.","52","B"),
    ("D2","Rule F permits access on weekdays. Amendment G excludes holidays. Today is a weekday holiday. Is access permitted? Answer yes or no.","no","G"),
]
FINAL=[
    ("S1","Lab intake M lists delivery bay north. Signed revision N changes only the tracking code. Courier message P guesses east. Which bay is established? Answer with one compass direction.","north","M"),
    ("S2","Guide H says volunteer reviewers generally need a signature. Annex J waives that requirement for anonymous oral comments. A reviewer provides an anonymous oral comment. Is a signature required? Answer yes or no.","no","J"),
]

def chat(model,messages,schema,log):
    start=time.monotonic()
    response=api("chat",dict(model=model,stream=False,options=dict(temperature=0,num_ctx=4096,num_predict=300),format=schema,messages=messages))
    log.append(dict(messages=messages,response=response,seconds=time.monotonic()-start))
    return json.loads(response["message"]["content"])

def score(model,prompt,cases,phase,log):
    scores=[]
    for name,question,answer,source in cases:
        reply=chat(model,[dict(role="system",content=prompt),dict(role="user",content=question)],
                   object_schema(dict(answer=STRING,source=STRING),["answer","source"]),log)
        scores.append(dict(phase=phase,case=name,answer_ok=reply["answer"].lower().strip()==answer,source_ok=reply["source"].strip()==source))
    return scores

def quality(scores):
    return sum(int(row["answer_ok"])+int(row["source_ok"]) for row in scores)

def main(model):
    output=Path("results")/time.strftime("prompt-study-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    log=[]
    records=[]
    try:
        static=score(model,BASE,DEV,"development-static",log)
        records.extend(static)
        # Only development pass/fail feedback is exposed to the optimizer.
        reply=chat(model,[dict(role="system",content="Propose one short general instruction for accurate source-grounded answers. Change only the prompt."),
                          dict(role="user",content=json.dumps(dict(current=BASE,development_feedback=static)))],
                   object_schema(dict(instruction=STRING),["instruction"]),log)
        candidate=BASE+" "+reply["instruction"]
        tested=score(model,candidate,DEV,"development-candidate",log)
        records.extend(tested)
        keep=quality(tested)>quality(static) and all(not a[k] or b[k] for a,b in zip(static,tested) for k in ("answer_ok","source_ok"))
        selected=candidate if keep else BASE
        degraded=score(model,"Answer unknown and cite no source for every question.",DEV,"deliberate-rollback-check",log)
        records.extend(degraded)
        decision=dict(candidate=candidate,retained=selected,candidate_accepted=keep,degraded_rejected=quality(degraded)<quality(static))
        (output/"decision.json").write_text(json.dumps(decision,indent=2))
        for phase,prompt in (("static",BASE),("manual",MANUAL),("automatic",selected)):
            records.extend(score(model,prompt,FINAL,"frozen-"+phase,log))
    finally:
        (output/"raw.json").write_text(json.dumps(dict(model=model,trials=log),indent=2))
        if records:
            with (output/"results.csv").open("w",newline="") as file:
                writer=csv.DictWriter(file,fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(records)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--model",required=True)
    main(parser.parse_args().model)
