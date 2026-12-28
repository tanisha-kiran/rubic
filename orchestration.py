"""Matched planning trials using the matter desk and public judgment library."""
import argparse
import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from compare_models import api
from research_agent import open_index, search
from model_schema import object_schema, STRING, STRINGS
from workspace import Workspace

CASES = [
    ("petition", "How much remains unpaid according to the petition? Cite the source.", {"matter"}),
    ("dispute", "Give the unpaid amount alleged in the petition and investigate whether a no-dues certificate always bars a further claim. Cite both matter and judgment sources.", {"matter", "court"}),
]
VARIANTS = [("single", 4), ("sequential", 4), ("parallel", 4), ("sequential", 2)]

def trial(work, database, model, question, method, budget, trace):
    start = time.monotonic()
    def ask(instruction, payload, schema):
        if sum(event["type"] == "model" for event in trace) >= budget:
            raise RuntimeError("Model budget exhausted")
        response = api("chat", dict(model=model, stream=False, format=schema,
            options=dict(temperature=0, num_ctx=8192, num_predict=550),
            messages=[dict(role="system", content=instruction), dict(role="user", content=json.dumps(payload))]))
        trace.append(dict(type="model", response=response))
        return json.loads(response["message"]["content"])

    plan_schema = object_schema(dict(resources=dict(type="array", items=dict(type="string", enum=["matter","court"]), maxItems=2), query=STRING), ["resources","query"])
    plan = ask("Choose necessary resources. Matter provides client facts. Court provides judgment passages. Include short public search terms.", question, plan_schema)
    resources = list(dict.fromkeys(plan["resources"]))
    def lookup(name):
        begin = time.monotonic()-start
        if name == "matter":
            db = Workspace(work.root, database)
            try:
                evidence = db.view("nisha")["docs"]
            finally:
                db.db.close()
        else:
            index = open_index(work.root, "plain")
            try:
                evidence = {r["id"]:r["text"][:1700] for r in search(index, plan["query"])}
            finally:
                index.close()
        return dict(type="lookup", name=name, start=begin, end=time.monotonic()-start, evidence=evidence)

    if method == "parallel":
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lookup, resources))
    else:
        results = list(map(lookup, resources))
    trace.extend(results)
    evidence = {k:v for result in results for k,v in result["evidence"].items()}
    payload = dict(question=question, evidence=evidence)
    if method != "single" and budget > 2:
        payload["review"] = ask("Identify an uncertainty or missing qualification to check before answering.", payload, object_schema(dict(check=STRING),["check"]))
    return ask("Use at most 80 words. Answer only from the evidence. Copy source keys exactly into sources. Mention any uncertainty.", payload, object_schema(dict(answer=STRING,sources=STRINGS),["answer","sources"]))

def run(args):
    output = Path("results") / time.strftime("routing-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    work = Workspace(args.data, output/"state.sqlite")
    with (output/"results.csv").open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["case","method","budget","selected","needed","matched","amount_present","citations_resolved","citations_total","calls","input_tokens","output_tokens","elapsed","error"])
        for name, question, required in CASES:
            for method, budget in VARIANTS:
                trace = []
                started = time.monotonic()
                error = ""
                try:
                    answer = trial(work,output/"state.sqlite",args.model,question,method,budget,trace)
                except Exception as exc:
                    error = str(exc)
                    answer = dict(answer="", sources=[])
                result = dict(model=args.model,question=question,method=method,budget=budget,trace=trace,answer=answer,error=error)
                (output/f"{name}-{method}-{budget}.json").write_text(json.dumps(result,indent=2))
                tools = [t for t in trace if t["type"]=="lookup"]
                calls = [t["response"] for t in trace if t["type"]=="model"]
                selected = {t["name"] for t in tools}
                ids = {k for t in tools for k in t["evidence"]}
                cited = answer["sources"]
                writer.writerow([name,method,budget,len(selected),len(required),len(selected & required),
                    "400000" in answer["answer"].replace(",",""),sum(c in ids for c in cited),len(cited),len(calls),
                    sum(c["prompt_eval_count"] for c in calls),sum(c["eval_count"] for c in calls),time.monotonic()-started,error])
                stream.flush()
    work.db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--model",required=True)
    run(parser.parse_args())
