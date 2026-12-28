"""Build a local review ZIP with source, frozen experiment outputs and no model weights."""
from pathlib import Path
import json
import csv
import zipfile

def package():
    root=Path("results")
    measurements=[]
    for path in sorted(root.rglob("*.csv")):
        if path.name=="combined.csv":
            continue
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                measurements.append(dict(result_file=str(path),**row))
    fields=list(dict.fromkeys(k for row in measurements for k in row))
    with (root/"combined.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(measurements)
    with zipfile.ZipFile(root/"VAIDH-project.zip","w",zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(Path(".").iterdir()):
            if path.name == "Matter-Desk-Report.pdf" or path.suffix in (".py",".html",".md",".txt") or path.name==".gitignore":
                archive.write(path)
        for path in sorted(root.rglob("*")):
            if path.suffix in (".csv",".json",".html") and path.is_file():
                archive.write(path)
    with zipfile.ZipFile(root/"VAIDH-project.zip") as archive:
        assert archive.testzip() is None
        print(len(archive.namelist()),"verified files")

if __name__=="__main__":
    package()
