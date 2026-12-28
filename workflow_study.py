"""Replay observation windows in fresh workers and verify actual saved effects."""
import argparse
import csv
import json
import subprocess
import sys
import sqlite3
import time
from pathlib import Path

def main(data):
    output=Path("results")/time.strftime("workflow-study-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    with (output/"results.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["strategy","sequence","event","observed_before_next_request","approval_expired","committed_reminders","worker_seconds"])
        for strategy in ("reactive","proactive","adaptive"):
            db=output/(strategy+".sqlite")
            seq=0
            while True:
                start=time.monotonic()
                response=subprocess.run([sys.executable,"workspace.py","--data",str(data),"--state",str(db),"--strategy",strategy,"step"],capture_output=True,text=True,check=True)
                view=json.loads(response.stdout)
                log=view["history"][0]
                seq+=1
                writer.writerow([strategy,seq,log["event"],any(word in log["detail"] for word in ("on document delivery","Flagged delivered")), "approval expired" in log["detail"],len(view["actions"]),time.monotonic()-start])
                if view["step"]==view["total"]:
                    with sqlite3.connect(db) as storage:
                        windows = [json.loads(r[0]) for r in storage.execute("SELECT snapshot FROM observations ORDER BY seq")]
                    (output/(strategy+"-windows.json")).write_text(json.dumps(windows,indent=2))
                    (output/(strategy+".json")).write_text(json.dumps(view,indent=2))
                    break

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    main(parser.parse_args().data)
