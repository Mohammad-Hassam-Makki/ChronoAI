"""Regenerate the joint planning report and machine-readable evidence."""
from department import ROOT, solve
import json
import csv


def render():
    data = solve(combined=True)
    template = (ROOT/"combined-template.html").read_text(encoding="utf8")
    payload = json.dumps(data).replace("<",r"\u003c")
    (ROOT/"Combined.html").write_text(template.replace("__DATA__",payload),encoding="utf8")
    with (ROOT/"evidence"/"combined.csv").open("w",encoding="utf8",newline="") as f:
        out = csv.writer(f)
        out.writerow(["Group","Day","Course","Room","Instructor","Minutes","Original","Greedy","Optimized"])
        for i,e in enumerate(data["events"]):
            starts = [r["times"][i] for r in data["results"].values()]
            out.writerow([e["g"],"Mon Tue Wed Thu Fri Sat".split()[e["d"]],e["title"],e["r"],e["f"],e["l"],
                          *(f"{t//60:02}:{t%60:02}" for t in starts)])


if __name__=="__main__":
    render()
