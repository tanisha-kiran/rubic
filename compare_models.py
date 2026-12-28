"""Matched, synthetic development pilot. Run after pulling the listed Ollama tags."""
import json
from pilot_report import report
import time
import urllib.request
from pathlib import Path

MODELS = ["qwen3:8b", "granite3.3:8b", "nemotron-mini:4b", "gemma3:4b", "llama3.2:3b"]
CASES = [
    ("revision", "Earlier notice N1 set hearing June 3 in Room 5. Amended notice N2 changes only the date to June 8. Later informal email E1 guesses June 9. Return fields date (June followed by day), room (integer), date_source (source ID).",
     {"date": "June 8", "room": 5, "date_source": "N2"}),
    ("exception", "Fictional authority P1 paragraph 4: signed receipts generally establish delivery. Paragraph 5: this rule excludes receipts signed under protest. The receipt here was signed under protest. Claim: the receipt establishes delivery under this rule. Return fields supported (boolean), exception_paragraph (integer), authority (ID).",
     {"supported": False, "exception_paragraph": 5, "authority": "P1"}),
]
def api(path, body=None):
    if body and path == "chat" and body.get("model", "").startswith("qwen3:"):
        body.setdefault("think", False)
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/" + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as response:
        return json.load(response)

def main(wait=False):
    output = Path("results") / time.strftime("pilot-%Y%m%d-%H%M%S")
    output.mkdir(parents=True)
    pending = list(MODELS)
    while pending:
        installed = {m["name"]: m["digest"] for m in api("tags")["models"]}
        model = next((name for name in pending if name in installed), None)
        if model is None:
            if not wait:
                print("Awaiting installation:", ", ".join(pending))
                break
            time.sleep(15)
            continue
        pending.remove(model)
        for case, prompt, expected in CASES:
            record = dict(model=model, digest=installed.get(model), case=case, expected=expected)
            start = time.monotonic()
            try:
                body = dict(model=model, stream=False, format="json", keep_alive=0,
                            options=dict(temperature=0, seed=42, num_ctx=4096, num_predict=512),
                            messages=[dict(role="user", content="Use only the supplied sources. Answer in JSON. " + prompt)])
                record["request"] = body
                result = api("chat", body)
                record["response"] = result
                answer = json.loads(result["message"]["content"])
                record["checks"] = {k: type(answer.get(k)) is type(v) and answer[k] == v for k,v in expected.items()}
                record["passed"] = all(record["checks"].values())
            except Exception as error:
                record.update(error=str(error), passed=False)
            record["seconds"] = round(time.monotonic()-start, 3)
            (output / (model.replace(":", "-") + "-" + case + ".json")).write_text(json.dumps(record, indent=2))
            report(output, MODELS)
            from package_results import package
            package()
            print(model, case, record["passed"], record.get("error", ""), flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", action="store_true")
    main(parser.parse_args().wait)
