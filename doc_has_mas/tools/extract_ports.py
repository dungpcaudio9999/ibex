#!/usr/bin/env python3
"""Extract the port list of RTL modules into Markdown tables (Port | Direction | Type/Width)."""
import re
import sys
from pathlib import Path

PORT_RE = re.compile(r"^\s*(input|output|inout)\s+(.*?)\s*([A-Za-z_][A-Za-z0-9_]*)\s*"
                     r"(\[[^\]]*\])?\s*,?\s*(//.*)?$")


def ports(path, module):
    text = Path(path).read_text(encoding="utf-8")
    m = re.search(rf"\bmodule\s+{module}\b", text)
    if not m:
        raise SystemExit(f"module {module} not found in {path}")
    body = text[m.end():]
    # The port list begins after the parameter list: find ") (" or "(\n" after "#(".
    start = body.find(")(") if "#(" in body[:200] else -1
    hdr_end = re.search(r"\n\);", body)
    hdr = body[:hdr_end.start()]
    rows, ifdef = [], None
    for line in hdr.splitlines():
        s = line.strip()
        if s.startswith("`ifdef"):
            ifdef = s.split()[1]
        elif s.startswith("`endif"):
            ifdef = None
        pm = PORT_RE.match(line)
        if not pm:
            continue
        d, typ, name, unpacked, cmt = pm.groups()
        typ = re.sub(r"\s+", " ", (typ or "").strip()) or "logic"
        if unpacked:
            typ += " " + unpacked
        note = (cmt or "").lstrip("/ ").strip()
        if ifdef:
            note = (f"[`{ifdef}`] " + note).strip()
        rows.append((name, d, typ, note))
    del start
    return rows


def table(rows):
    out = ["| Port | Chiều | Kiểu / độ rộng | Ghi chú trong RTL |", "|---|---|---|---|"]
    for n, d, t, c in rows:
        t = t.replace("|", "\\|")
        c = c.replace("|", "\\|")
        out.append(f"| `{n}` | {d} | `{t}` | {c} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(table(ports(sys.argv[1], sys.argv[2])))
