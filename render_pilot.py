"""Produce a portable view from the same solver used for validation."""
import json
from umt import ROOT,compare


def render(data,path):
    results = compare(data)
    template = (ROOT/"pilot-template.html").read_text(encoding="utf8")
    payload = json.dumps(results).replace("<",r"\u003c")
    path.write_text(template.replace("__PILOT__",payload),encoding="utf8")
    return results


if __name__=="__main__":
    results = render(json.loads((ROOT/"pilot.json").read_text()),ROOT/"UMT.html")
    (ROOT/"evidence"/"comparison.json").write_text(json.dumps(results,indent=2))
