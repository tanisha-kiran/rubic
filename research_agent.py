"""Local research prototype: permission-scoped matter lookup and public passage search."""
import argparse
import json
import re
import sqlite3
from pathlib import Path
from compare_models import api
from model_schema import PLAN,REVIEW,FINDINGS,object_schema,STRING
from research_tools import unit, vector_hits

def rows(path):
    with path.open() as stream:
        yield from (json.loads(line) for line in stream)

def open_index(root, profile):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE VIRTUAL TABLE passages USING fts5(id UNINDEXED, doc UNINDEXED, pos UNINDEXED, text)")
    for r in rows(root / "rag" / profile / "chunks.jsonl"):
        db.execute("INSERT INTO passages VALUES(?,?,?,?)", (r["chunk_id"], r["document_id"], r["chunk_number"], r["text"]))
    return db

def search(db, query):
    stop = set("a an the in on of is are to for and or that this what if as with it".split())
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in stop][:40]
    if not words:
        return []
    match = " OR ".join(f'"{w}"' for w in words)
    return list(db.execute("SELECT * FROM passages WHERE passages MATCH ? ORDER BY rank LIMIT 3", (match,)))

def permitted(root, actor, matter, versions):
    people = json.loads((root / "story/characters.json").read_text())["characters"]
    person = next((p for p in people if p["actor_id"] == actor), None)
    if not person or matter not in person["allowed_matters"]:
        raise PermissionError("Matter access denied")
    return {r["document_id"] + ":" + r["version"]: r["text"] for r in rows(root / "story/documents.jsonl")
            if r["org"] == person["org"] and r["matter"] == matter and r["visibility"] in person["allowed_visibility"]
            and r["document_id"] + ":" + r["version"] in versions}

def run(args):
    case = next(q for q in rows(args.data / "research/questions.jsonl") if q["question_id"] == args.question)
    sources = permitted(args.data, case["actor_id"], case["matter"], case["context_versions"])
    for seed in case.get("seed_document_ids", []):
        for record in rows(args.data / "rag" / args.profile / "chunks.jsonl"):
            if record["document_id"] == seed:
                sources[record["chunk_id"]] = record["text"][:1800]
                break
    offered = case.get("offered_passage")
    if offered:
        for record in rows(args.data / "documents/judgments.jsonl"):
            if record["document_id"] == offered["document_id"]:
                key = f"{record['document_id']}:{offered['source_version']}:{offered['start']}-{offered['end']}"
                sources[key] = record["text"][offered["start"]:offered["end"]]
                break
    trace = []
    try:
        investigate(args.data, args.profile, args.model, args.strategy, case["question"], sources, trace)
    finally:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(dict(model=args.model, strategy=args.strategy, question=args.question, profile=args.profile, trace=trace), indent=2))

def investigate(root, profile, model, strategy, question, sources, trace):
    db = open_index(root, profile)
    def ask(instruction, payload, schema):
        response = api("chat", dict(model=model, stream=False, format=schema, options=dict(temperature=0, num_ctx=8192, num_predict=900),
                                    messages=[dict(role="system", content=instruction), dict(role="user", content=json.dumps(payload))]))
        raw = response["message"]["content"]
        try:
            reply = json.loads(raw)
        except json.JSONDecodeError:
            trace.append(dict(event="invalid_response", raw=raw, stop=response.get("done_reason"),
                              input_tokens=response.get("prompt_eval_count"), output_tokens=response.get("eval_count")))
            raise ValueError("The model returned incomplete structured output")
        trace.append(dict(event="model", output=reply, input_tokens=response.get("prompt_eval_count"), output_tokens=response.get("eval_count")))
        return reply
    def add_hits(hits):
        for hit in hits:
            sources[hit["id"]] = hit["text"][:1800]
        trace.append(dict(event="retrieve", passages=[h["id"] for h in hits]))
    try:
        examples = list(rows(root / "rag/query_examples.jsonl"))
        units = json.loads((root / "units/manifest.json").read_text())["units"]
        route_schema = object_schema({"search_query":STRING, "vector_query":{"type":"string","enum":[""]+[e["query_id"] for e in examples]},
                                      "resource":{"type":"string","enum":[""]+[u["unit_id"] for u in units]}},
                                     ["search_query","vector_query","resource"])
        plan = ask("Choose search terms and optionally a relevant supplied vector query and NLP unit. Empty string skips an optional tool.",
                   dict(question=question, queries=examples, resources=[u["unit_id"] for u in units]), route_schema)
        hits = search(db, plan["search_query"])
        add_hits(hits)
        if plan.get("vector_query"):
            try:
                for row in vector_hits(root,profile,plan["vector_query"]):
                    sources[row["id"]] = row["text"][:1800]
                trace.append(dict(event="vector_search", profile=profile, query=plan["vector_query"]))
            except ImportError:
                trace.append(dict(event="unavailable", tool="vector_search", reason="NumPy missing"))
        if hits and plan.get("resource"):
            resource = unit(root, plan["resource"], hits[0]["doc"])
            key = hits[0]["doc"] + ":" + plan["resource"]
            sources[key] = "Generated annotation. Verify against judgment: " + str(resource.get("data",""))[:800]
            trace.append(dict(event="resource", id=key))
        if strategy == "neighbors" and hits:
            first = hits[0]
            add_hits(list(db.execute("SELECT * FROM passages WHERE doc=? AND pos IN (?,?)", (first["doc"], int(first["pos"])-1, int(first["pos"])+1))))
        def draft():
            return ask('Use only supplied evidence. Return a compact JSON object with at most three findings (claim and source_id), and one sentence of uncertainty. Limit each claim to 25 words.', dict(question=question, evidence=sources), FINDINGS)
        answer = draft()
        review = ask('Check draft against supplied sources for missing exceptions, contradictions or irrelevant citations. Return JSON with concern and followup_query (empty string if sufficient).', dict(draft=answer, evidence=sources), REVIEW)
        if strategy == "adaptive" and review.get("followup_query"):
            add_hits(search(db, review["followup_query"]))
            try:
                answer = draft()
            except ValueError as error:
                answer = {"findings": [], "uncertainty": str(error), "outcome": "abstained"}
        if strategy == "adaptive":
            verified = []
            uncertain = []
            schema = object_schema(dict(supported=dict(type="boolean"), source=STRING), ["supported", "source"])
            for finding in answer.get("findings", [])[:3]:
                claim = finding["claim"]
                packet = {hit["id"]:hit["text"] for hit in search(db, claim)}
                original = finding["source_id"]
                if original in sources and original not in packet and original.startswith("matter-"):
                    packet[original] = sources[original]
                if not packet:
                    uncertain.append(claim)
                    continue
                decision = ask("Is the claim supported by the supplied evidence? Cite the exact matching source ID. Return false if uncertain.",
                               dict(claim=claim, evidence=packet), schema)
                source = decision["source"]
                accepted = decision["supported"] and source in packet
                trace.append(dict(event="claim_check", claim=claim, passages=list(packet), accepted=accepted, source=source))
                if accepted:
                    sources[source] = packet[source]
                    verified.append(dict(claim=claim, source_id=source))
                else:
                    uncertain.append(claim)
            if uncertain:
                answer = dict(answer, uncertainty=answer.get("uncertainty","") + " Verification was inconclusive for " + str(len(uncertain)) + " finding(s).")
            answer = dict(answer, findings=verified)
        trace.append(dict(event="finish", answer=answer, source_ids=list(sources), stop="bounded verification complete"))
        return answer
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--question", choices=["R01","R02"], required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--profile", choices=["plain","metadata"], default="plain")
    parser.add_argument("--strategy", choices=["once","neighbors","adaptive"], default="adaptive")
    parser.add_argument("--output", required=True, type=Path)
    run(parser.parse_args())
