#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
# Copyright (C) 2026 Maker Hip
"""Adds sounds to the END of the built-in list without moving any older one (so the sound numbers, the tests and the MY
slots of the older sounds stay where they are):

    tools/append_sounds.py CUR_HEADER CUR_MD NEW_HEADER NEW_MD OUT_HEADER OUT_MD "NAME" ["NAME" ...]

CUR is app/sounds_data.h and app/SOUNDS.md as they are; NEW is what tools/make_sounds.py makes from
tools/drumx_sounds.json; the named sounds are taken from NEW, in the order given, and written after the last of CUR.
Nothing of CUR is changed (a sound already in CUR by that name is refused)."""
import re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from compose_sounds import parse_header, parse_md


def main(a):
    ch, cm, nh, nm, outh, outm = a[1:7]
    names = a[7:]
    carr, crows = parse_header(ch)
    narr, nrows = parse_header(nh)
    cmd_rows = [l for l in open(cm).read().splitlines()]
    nmd = {}
    for l in open(nm).read().splitlines():
        m = re.match(r"^\| (\d+) \| ([A-Z]+) \| ([^|]*) \|(.*)$", l)
        if m:
            nmd[m.group(3).strip()] = (m.group(2), m.group(3).strip(), m.group(4))
    assert not any(r["name"] in names for r in crows), "a sound of that name is already in the list"
    text = open(ch).read()
    n0 = len(crows)
    arrays, table, doc_rows, add_bytes, add_ck = [], [], [], 0, 0
    for k, name in enumerate(names):
        r = next(r for r in nrows if r["name"] == name)
        n = n0 + k
        s = narr[("SND", r["snd"])]
        arrays.append(re.sub(r"SND_\d+\[", f"SND_{n}[", s, count=1))
        add_bytes += int(re.search(r"\[(\d+)\]", s).group(1)) * (2 if "int16_t" in s else 1)
        ck = "0"
        if r["ck"] is not None:
            c = narr[("CK", r["ck"])]
            arrays.append(re.sub(r"CK_\d+\[", f"CK_{n}[", c, count=1))
            add_ck += int(re.search(r"\[(\d+)\]", c).group(1))
            ck = f"CK_{n}"
        table.append(f'    {{"{r["name"]}", SND_{n}, {r["mid"]}, {ck}}},')
        cat, nme, rest = nmd[name]
        doc_rows.append(f"| {n + 1} | {cat} | {nme} |{rest}")
    i = text.index("\nstatic const sound_t SOUNDS[] = {")
    j = text.index("};", i)
    text = text[:i].rstrip("\n") + "\n" + "\n".join(arrays) + "\n" + text[i:j].rstrip("\n") + "\n" + "\n".join(table) + "\n" + text[j:]
    text = re.sub(r"#define NSOUNDS \d+u", f"#define NSOUNDS {n0 + len(names)}u", text)
    open(outh, "w").write(text)
    out = []
    last_row = max(k for k, l in enumerate(cmd_rows) if re.match(r"^\| \d+ \| [A-Z]+ \|", l))
    for k, l in enumerate(cmd_rows):
        out.append(l)
        if k == last_row:
            out += doc_rows

    md = "\n".join(out) + "\n"
    m = re.search(r"^(\d+) sounds, ([\d.]+) KiB \(and (\d+) B of decoder states\): (.*)\.$", md, re.M)
    cats = dict((c.split()[0], int(c.split()[1])) for c in m.group(4).split(", "))
    for name in names:
        cats[nmd[name][0]] = cats.get(nmd[name][0], 0) + 1
    new = f"{n0 + len(names)} sounds, {float(m.group(2)) + add_bytes / 1024:.1f} KiB (and {int(m.group(3)) + add_ck} B of decoder states): " + ", ".join(f"{c} {k}" for c, k in cats.items()) + "."
    md = md.replace(m.group(0), new, 1)
    open(outm, "w").write(md)
    print(f"{n0 + len(names)} sounds, +{add_bytes} B, +{add_ck} B of states")


main(sys.argv)
