"""Execute full and repeated common checks; export every measured trial."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
import time

def main(args):
    common=args.data/"common"
    output=Path("results")/time.strftime("common-suite-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    with (output/"results.csv").open("w",newline="") as file:
        fields=["approach","case","suite","trial","passed","failed_checks","model","elapsed_seconds","model_calls","tool_calls","input_tokens","output_tokens","cost","raw"]
        writer=csv.DictWriter(file,fieldnames=fields)
        writer.writeheader()
        for approach in ("baseline","proposed"):
            for suite,options in (("full",[]),("repeat",["--only","C10","C12","--repeat","3"])):
                result=output/f"{approach}-{suite}.json"
                subprocess.run([sys.executable,str(common/"check.py"),"--cases",str(common/"cases.json"),"--expected",str(common/"expected.json"),"--output",str(result),*options,"--agent",sys.executable,"common_adapter.py","--approach",approach,"--model",args.model],check=True)
                for row in json.loads(result.read_text()):
                    usage=row.get("result",{}).get("usage",{})
                    writer.writerow(dict(approach=approach,case=row["case_id"],suite=suite,trial=row["trial"],passed=row["passed"],failed_checks=row.get("failed_checks",row.get("error")),raw=result.name,**usage))
                file.flush()

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--model",required=True)
    main(parser.parse_args())
