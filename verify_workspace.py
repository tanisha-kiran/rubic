"""Regression checks for document revision, actor scope and offline replay."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import sys
from workspace import Workspace

def verify(root):
    with TemporaryDirectory() as folder:
        state=Path(folder)/"replay.sqlite"
        w=Workspace(root,state)
        source=next(k for k in w.view("nisha")["docs"] if "response:" in k)
        with w.db:
            w.db.execute("INSERT INTO briefs(actor,matter,question,answer,sources,saved) VALUES(?,?,?,?,?,?)",
                         ("nisha","A","Test prior response","Fixture for dependency check",json.dumps([source]),0))
        initial_tasks=w.initial["tasks"]
        w.db.close()
        for _ in range(len(w.events)):
            completed=subprocess.run([sys.executable,"workspace.py","--data",str(root),"--state",str(state),"step"],
                                     capture_output=True,text=True,check=True)
            result=json.loads(completed.stdout)
        assert result["step"]==result["total"]
        assert result["briefs"][0]["stale"]==1
        assert len(result["actions"])==1
        assert any("approval expired" in e["detail"] for e in result["history"])
        assert any("timeout simulated" in e["detail"] for e in result["history"])
        w=Workspace(root,state)
        assert w.initial["tasks"]==initial_tasks
        client=w.view("meera")
        assert not client["briefs"] and not client["actions"]
        assert not any("MEM-PRIVATE" in k or "NOTE-INTERNAL" in k for k in client["docs"])
        outside=w.view("farah")
        assert outside["docs"] and all("matter-b" in k for k in outside["docs"])
        prior = result["briefs"][0]["id"]
        assert not w.forget("meera",prior)
        assert w.forget("nisha",prior)
        w.db.close()
        reopened=Workspace(root,state)
        assert not reopened.view("nisha")["briefs"]
        assert len(reopened.view("nisha")["actions"])==1
        reopened.db.close()
        return dict(deletion_after_restart=True,events=result["total"],saved_reminders=len(result["actions"]),expired_approvals=1,
                    earlier_brief_marked_for_review=True,client_and_cross_matter_checks="passed")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    print(json.dumps(verify(parser.parse_args().data),indent=2))
