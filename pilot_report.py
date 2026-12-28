"""Render the measured pilot as a standalone, local evidence viewer."""
import json
from html import escape
from pathlib import Path

STYLES = """
*{box-sizing:border-box}body{margin:0;background:#f4f4ee;color:#172e2a;font:16px/1.55 system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:6vh 5vw}header{border-top:6px solid #b64d29;padding:28px 0}
h1{font:clamp(38px,7vw,74px)/1.02 Georgia,serif;letter-spacing:-.045em;margin:0 0 18px}
h2{margin:30px 0 12px;font:28px Georgia,serif}details{background:#fff;border:1px solid #cfd5ca;border-radius:8px;margin:6px 0}
summary{cursor:pointer;padding:16px;display:flex;justify-content:space-between;gap:10px}summary:focus-visible{outline:3px solid #387465}
section{padding:0 20px 18px}.ok{color:#1d614b}.miss{color:#963c22}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f5ef;padding:12px}
small{color:#52635d}footer{margin-top:30px;border-top:1px solid #cfd5ca;padding-top:12px}
"""
def report(directory, models):
    directory = Path(directory)
    records = [json.loads(path.read_text()) for path in sorted(directory.glob("*.json"))]
    blocks = []
    for model in models:
        blocks.append("<h2>" + escape(model) + "</h2>")
        trials = [r for r in records if r["model"] == model]
        if not trials:
            blocks.append("<p><small>Awaiting first trial</small></p>")
        for row in trials:
            checks = row.get("checks", {})
            status = "Passed" if row["passed"] else "Execution error" if "error" in row else "Missed check"
            title = {"revision":"Amended hearing notice","exception":"Exception in a cited authority"}[row["case"]]
            response = row.get("response", {})
            answer = response.get("message", {}).get("content", row.get("error", ""))
            source = row["request"]["messages"][0]["content"]
            blocks.append(f"""<details><summary><strong>{title}</strong><b class="{'ok' if row['passed'] else 'miss'}">{status}</b></summary>
<section><h3>Source and question</h3><p>{escape(source)}</p><h3>Model answer</h3><pre>{escape(answer)}</pre>
<h3>Checked fields</h3><ul>""")
            for field, expected in row["expected"].items():
                verdict = "Pass" if checks.get(field) else "Unscored" if not checks else "Miss"
                blocks.append(f"<li>{escape(field)} · expected {escape(str(expected))} · {verdict}</li>")
            blocks.append(f"</ul><small>{row['seconds']} s elapsed · {response.get('prompt_eval_count','—')} input tokens · {response.get('eval_count','—')} output tokens</small></section></details>")
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evidence review · VAIDH pilot</title><style>{STYLES}</style><main><header><h1>Evidence review</h1>
<p>Five local models read the same amended notice and fictional authority. Open a result to inspect its source and scoring.</p>
<strong>{sum(r['passed'] for r in records)} of {len(records)} attempted cases passed all three field checks.</strong></header>
{''.join(blocks)}<footer>Development pilot · One trial per model and case · Elapsed time includes local model loading.</footer></main></html>"""
    (directory / "index.html").write_text(page)
    latest = directory.parent / "pilot.html"
    temporary = latest.with_suffix(".tmp")
    temporary.write_text(page)
    temporary.replace(latest)
