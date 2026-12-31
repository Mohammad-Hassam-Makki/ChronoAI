import json
import threading
from tempfile import TemporaryDirectory
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError
import unittest
from server import make_server


class Dashboard(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        srv = make_server(Path(tmp.name)/"runs.sqlite")
        self.addCleanup(srv.server_close)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.base = f"http://127.0.0.1:{srv.server_port}"
        self.client = build_opener(ProxyHandler({}))

    def call(self, path, body=None, **headers):
        raw = json.dumps(body).encode() if body else None
        req = Request(self.base+path,raw,{"Content-Type":"application/json",**headers})
        with self.client.open(req,timeout=6) as response:
            return json.load(response)

    def test_session(self):
        self.assertIsNone(self.call("/latest"))
        d = self.call("/sample")
        d["classes"].append(["A9","Ethics","Sara"])
        first = self.call("/solve",dict(data=d))
        self.assertEqual(first["optimized"]["count"],31)
        t,r = first["optimized"]["plan"][0]
        fixed = self.call("/solve",dict(repair=first["id"],block=[r,t]))
        self.assertNotEqual([t,r],fixed["optimized"]["plan"][0])
        self.assertEqual(fixed["optimized"]["conflicts"],0)
        d["rooms"]={"Small":15}
        with self.assertRaises(HTTPError) as err:
            self.call("/solve",dict(data=d))
        err.exception.close()
        self.assertEqual(err.exception.code,400)
        self.assertEqual(self.call("/latest"),fixed)

    def test_isolation(self):
        for path,headers in [("/runs.sqlite",{}),("/latest",{"Origin":"https://example.org"})]:
            with self.assertRaises(HTTPError) as err:
                self.call(path,**headers)
            err.exception.close()
            self.assertIn(err.exception.code,[403,404])

