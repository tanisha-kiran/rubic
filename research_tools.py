"""Read a supplied public NLP unit or search with a supplied example vector."""
import argparse
import json
from pathlib import Path

def unit(root, unit_id, document):
    manifest=json.loads((root/"units/manifest.json").read_text())
    entry=next(u for u in manifest["units"] if u["unit_id"]==unit_id)
    with (root/entry["source_file"]).open() as file:
        return next(r for r in map(json.loads,file) if r["document_id"]==document)

def vector_hits(root, profile, query_id, limit=3):
    import numpy as np
    examples=[json.loads(s) for s in (root/"rag/query_examples.jsonl").read_text().splitlines()]
    index=next(i for i,r in enumerate(examples) if r["query_id"]==query_id)
    query=np.load(root/"rag/query_embeddings.npy",allow_pickle=False)[index]
    doc_vectors=np.load(root/"rag"/profile/"embeddings.npy",allow_pickle=False)
    scores=doc_vectors@query/(np.linalg.norm(doc_vectors,axis=1)*np.linalg.norm(query))
    chunks=[json.loads(s) for s in (root/"rag"/profile/"chunks.jsonl").read_text().splitlines()]
    return [dict(id=chunks[i]["chunk_id"],text=chunks[i]["text"],score=float(scores[i])) for i in np.argsort(-scores)[:limit]]

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    commands=parser.add_subparsers(dest="command",required=True)
    resource=commands.add_parser("unit")
    resource.add_argument("unit_id");resource.add_argument("document")
    vector=commands.add_parser("vectors")
    vector.add_argument("profile",choices=["plain","metadata"]);vector.add_argument("query_id")
    args=parser.parse_args()
    result=unit(args.data,args.unit_id,args.document) if args.command=="unit" else vector_hits(args.data,args.profile,args.query_id)
    print(json.dumps(result,indent=2))
