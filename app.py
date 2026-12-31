"""Local B01 runner, exports and history."""
import argparse
import csv
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from model import validate, greedy
from search import optimize

ROOT = Path(__file__).resolve().parent
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday"]
TIMES = ["08:00","09:30","11:00","13:00"]


def run(d, old=None, db=ROOT/"runs.sqlite"):
    validate(d)
    result = dict(data=d, baseline=greedy(d), optimized=optimize(d,old))
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, created DEFAULT CURRENT_TIMESTAMP, payload TEXT)")
        result["id"] = con.execute("INSERT INTO runs(payload) VALUES (?)",
                                   (json.dumps(result),)).lastrowid
    return result


def export(result, folder):
    folder.mkdir(exist_ok=True)
    (folder/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    with (folder/"schedule.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Day","Time","Room","Section","Course","Instructor"])
        for (t,r),row in sorted(zip(result["optimized"]["plan"],result["data"]["classes"])):
            writer.writerow([DAYS[t//4],TIMES[t%4],r,*row])
    content = (ROOT/"report.html").read_text(encoding="utf-8")
    (folder/"index.html").write_text(content.replace("__RESULT__",json.dumps(result).replace("<",r"\u003c")),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input",nargs="?",type=Path,default=ROOT/"sample.json")
    parser.add_argument("--close",nargs=2,metavar=("RESOURCE","SLOT"))
    parser.add_argument("--open",action="store_true")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    old = None
    if args.close:
        if not isinstance(data,dict) or "optimized" not in data:
            parser.error("Pass a result.json as input to repair.")
        old = data["optimized"]["plan"]
        data = data["data"]
        name, slot = args.close
        data["blocked"].append([name,int(slot)])
    result = run(data,old)
    folder = ROOT/f"run-{result['id']}"
    export(result,folder)
    for key in ("baseline","optimized"):
        print(key,{k:v for k,v in result[key].items() if k!="plan"})
    print(folder)
    if args.open:
        import webbrowser
        webbrowser.open((folder/"index.html").as_uri())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
        raise SystemExit(f"Cannot schedule: {error}")

