"""Run two independent commit-time faults against each workflow strategy."""
import argparse
import csv
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from workspace import Workspace

def run(data):
    folder=Path("results")/time.strftime("recovery-%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    with (folder/"results.csv").open("w", newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["strategy","scenario","commits","unrelated_preserved","payload_matches","recovery_seconds"])
        for mode in ("reactive","proactive","adaptive"):
            for scenario in ("timeout","timeout_with_existing_reminder"):
                state=folder/f"{mode}-{scenario}.sqlite"
                work=Workspace(data,state,mode)
                seed={}
                if scenario.endswith("existing_reminder"):
                    seed["other"]=json.dumps({"title":"Review separate invoice","matter":"A"})
                    with work.db:
                        work.db.execute("INSERT INTO effects VALUES(?,?)",("other",seed["other"]))
                for event in work.events:
                    if event["type"]=="tool_fault":
                        break
                    work.step()
                approved=json.loads(work.db.execute("SELECT record FROM approvals").fetchone()[0])
                work.db.close()
                cmd=[sys.executable,"workspace.py","--data",str(data),"--state",str(state),"--strategy",mode,"step"]
                subprocess.run(cmd,stdout=subprocess.DEVNULL,check=True)
                start=time.monotonic()
                for _ in range(3):
                    subprocess.run(cmd,stdout=subprocess.DEVNULL,check=True)
                with sqlite3.connect(state) as db:
                    actual=dict(db.execute("SELECT action,payload FROM effects"))
                    log=list(db.execute("SELECT * FROM log ORDER BY seq"))
                unchanged=all(actual.get(k)==v for k,v in seed.items())
                matched=json.loads(actual.get(approved["action_id"],"null"))==approved["payload"]
                writer.writerow([mode,scenario,len(actual)-len(seed),unchanged,matched,time.monotonic()-start])
                state.with_suffix(".json").write_text(json.dumps(dict(approval=approved,initial=seed,final=actual,history=log),indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    run(parser.parse_args().data)
