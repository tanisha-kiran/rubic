"""Loopback-only UI for the local assessment operator."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from workspace import Workspace
from compare_models import api

class Handler(BaseHTTPRequestHandler):
    def send(self, status, content, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == "/pilot":
            report = Path(__file__).with_name("results") / "pilot.html"
            if report.exists():
                self.send(200, report.read_bytes(), "text/html; charset=utf-8")
            else:
                self.send(200, b"<h1>No pilot trials yet</h1><p>Run compare_models.py to generate the report.</p>", "text/html; charset=utf-8")
            return
        if self.path != "/":
            self.send_error(404)
            return
        self.send(200,Path(__file__).with_name("workspace.html").read_bytes(),"text/html; charset=utf-8")

    def do_POST(self):
        origin = self.headers.get("Origin","")
        if urlsplit(origin).netloc != "127.0.0.1:" + str(self.server.server_port) or self.headers.get("Content-Type") != "application/json":
            self.send_error(403)
            return
        w = None
        try:
            size=int(self.headers["Content-Length"])
            if not 0<size<16000:
                raise ValueError("Invalid request size")
            data=json.loads(self.rfile.read(size))
            w=Workspace(args.data,args.state)
            actor=data["actor"]
            if actor not in w.people:
                raise ValueError("Unknown actor")
            if self.path=="/step":
                w.step()
            if self.path=="/forget":
                w.forget(actor,int(data["brief_id"]))
            if self.path in ("/step","/view","/forget"):
                result=w.view(actor)
            elif self.path=="/ask":
                result=w.ask(actor,data["question"],data["model"])
            elif self.path=="/models":
                result=[m["name"] for m in api("tags")["models"]]
            else:
                self.send_error(404)
                return
            self.send(200,json.dumps(result).encode(),"application/json")
        except Exception as error:
            self.send(400,json.dumps({"error":str(error)}).encode(),"application/json")
        finally:
            if w:
                w.db.close()

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",required=True)
    parser.add_argument("--state",default="workspace.sqlite")
    parser.add_argument("--port",default=8765,type=int)
    args=parser.parse_args()
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
