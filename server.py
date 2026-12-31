"""Single-user loopback API. Only expose dashboard assets and validated operations."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sqlite3
import webbrowser
import sys
import hashlib
import base64
from app import ROOT, run
import studio

ASSETS = {"/studio": ("studio.html","text/html"), "/studio.js": ("studio.js","text/javascript"), "/studio.css": ("studio.css","text/css"), "/Combined.html": ("Combined.html","text/html"), "/Department.html": ("Department.html","text/html"), "/UMT.html": ("UMT.html","text/html"), "/": ("index.html","text/html"), "/ui.js": ("ui.js","text/javascript"),
          "/style.css": ("style.css","text/css"), "/sample": ("sample.json","application/json")}


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200, mime="application/json"):
        if not isinstance(data,bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        if self.path in ("/Combined.html","/UMT.html","/Department.html") and status == 200:
            script = data.split(b"<script>")[1].split(b"</script>")[0].replace(b"\r\n",b"\n")
            digest = base64.b64encode(hashlib.sha256(script).digest()).decode()
            self.send_header("Content-Security-Policy",f"default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{digest}'; frame-ancestors 'none'")
        else:
            self.send_header("Content-Security-Policy","default-src 'self'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host")==host and self.headers.get("Origin","http://"+host)=="http://"+host

    def do_GET(self):
        if not self.allowed():
            return self.reply({},403)
        if self.path == "/real":
            return self.reply(studio.dataset())
        if self.path in ASSETS:
            file, mime = ASSETS[self.path]
            return self.reply((ROOT/file).read_bytes(),200,mime)
        if self.path == "/latest":
            if self.server.db.exists():
                with closing(sqlite3.connect(self.server.db)) as con:
                    if con.execute("SELECT name FROM sqlite_master WHERE name='runs'").fetchone():
                        row = con.execute("SELECT id,payload FROM runs ORDER BY id DESC LIMIT 1").fetchone()
                        if row:
                            return self.reply(dict(json.loads(row[1]),id=row[0]))
            return self.reply(None)
        self.reply({},404)

    def do_POST(self):
        if not self.allowed() or self.headers.get("Content-Type")!="application/json":
            return self.reply({},403)
        if self.path in ("/import","/plan"):
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=3000000:
                    raise ValueError("Use a file under 2 MB.")
                body=json.loads(self.rfile.read(size))
                if self.path=="/import":
                    raw=base64.b64decode(body["xlsx"],validate=True)
                    if not raw:
                        raise ValueError("Empty workbook")
                    result=studio.dataset(raw)
                elif body["mode"]=="preview":
                    result=studio.preview_times(body["data"])
                elif body["mode"]=="room":
                    result=studio.assign_room(body["data"],body["index"],body["room"])
                else:
                    result=studio.process(body["data"],body["mode"])
                return self.reply(result)
            except Exception as error:
                message=str(error) if type(error)==ValueError else "Check the Spring 2026 AI and DS template or workspace data."
                return self.reply({"error":message},400)
        if self.path != "/solve":
            return self.reply({},404)
        try:
            size = int(self.headers.get("Content-Length",0))
            if not 0 < size <= 100000:
                raise ValueError("Expected JSON under 100 KB.")
            body = json.loads(self.rfile.read(size))
            if "repair" in body:
                with closing(sqlite3.connect(self.server.db)) as con:
                    record = con.execute("SELECT payload FROM runs WHERE id=?",(body["repair"],)).fetchone()
                if not record:
                    raise ValueError("Run missing. Generate a new week.")
                prior = json.loads(record[0])
                d = prior["data"]
                if body["block"] in d["blocked"]:
                    raise ValueError("This period is already blocked.")
                d["blocked"].append(body["block"])
                result = run(d,prior["optimized"]["plan"],self.server.db)
            else:
                result = run(body["data"],db=self.server.db)
            self.reply(result)
        except (KeyError, TypeError, ValueError, sqlite3.Error, OverflowError, RecursionError) as exc:
            self.reply({"error":str(exc)},400)


def make_server(db=ROOT/"runs.sqlite"):
    server = ThreadingHTTPServer(("127.0.0.1",0),Handler)
    server.db = db
    return server


if __name__ == "__main__":
    with make_server() as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print("ChronoAI is running at",url+"studio","  |  Ctrl+C to stop",flush=True)
        if "--no-browser" not in sys.argv:
            webbrowser.open(url+"studio")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
