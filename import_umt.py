"""Offline importer for trusted UMT S2026 AI and DS workbooks."""
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from pathlib import Path
import posixpath
import sys
import json
from umt import parse, ROOT


def sheets_from(path):
    with ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>30000000:
            raise ValueError("Workbook exceeds pilot size limit")
        def xml(name):
            return ET.fromstring(z.read(name))
        def value(n):
            return "".join(t.text or "" for t in n.findall(".//{*}t"))
        strings = [value(n) for n in xml("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in z.namelist() else []
        rels = {r.get("Id"):r.get("Target") for r in xml("xl/_rels/workbook.xml.rels")}
        sheets = {}
        for sheet in xml("xl/workbook.xml").findall(".//{*}sheet"):
            name = sheet.get("name").strip().upper()
            if name not in ("AI","DS"):
                continue
            rid = next(v for k,v in sheet.attrib.items() if k.endswith("}id"))
            target = posixpath.normpath(posixpath.join("xl",rels[rid])).lstrip("/")
            table = []
            for row in xml(target).findall(".//{*}row"):
                cells = [""]*13
                for c in row.findall("{*}c"):
                    col = c.get("r").rstrip("0123456789")
                    if len(col)!=1 or col>"Z":
                        continue
                    index = ord(col)-65
                    if not 0<=index<13:
                        continue
                    x = c.findtext("{*}v","")
                    if c.get("t")=="s":
                        x = strings[int(x)]
                    elif c.get("t")=="inlineStr":
                        x = value(c)
                    cells[index] = x.strip()
                if any(cells):
                    table.append(cells)
            sheets[name] = table
        return sheets

def read_book(path):
    sheets = sheets_from(path)
    return parse(sheets["AI"]+sheets["DS"])


if __name__=="__main__":
    from render_pilot import render
    data = read_book(sys.argv[1])
    render(data,ROOT/"imported.html")
    print("Review imported.html locally. Unparsed non-pilot cells:",data["unparsed"])
