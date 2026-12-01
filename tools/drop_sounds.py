#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
# Copyright (C) 2026 Maker Hip
"""Takes the sounds of compose_sounds.DROP out of app/sounds_data.h and app/SOUNDS.md, as they are (no sources needed):

    tools/drop_sounds.py app/sounds_data.h app/SOUNDS.md

The arrays are renumbered (SND_n, CK_n follow the list), the table's numbers and the totals are made again. Run twice it
does nothing the second time. Not a new way to make the sounds: compose_sounds.py does the same with the same DROP list."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose_sounds import DROP

def main(a):
    hp, mp = a[1], a[2]
    text = open(hp).read()
    arrs = {}
    for m in re.finditer(r"^(static const (?:uint8_t|int16_t) (SND|CK)_(\d+)\[(\d+)\] = \{.*\};)$", text, re.M):
        arrs[(m.group(2), int(m.group(3)))] = m.group(1)
    rows = [(m.group(1), int(m.group(2)), m.group(3), int(m.group(5)) if m.group(5) else None)
            for m in re.finditer(r'^    \{"([^"]+)", SND_(\d+), (.*), (CK_(\d+)|0)\},$', text, re.M)]
    md = open(mp).read().splitlines()
    mrows = [i for i, l in enumerate(md) if re.match(r"^\| \d+ \| [A-Z]+ \| ", l)]
    assert len(rows) == len(mrows), "header and list disagree"
    keep = [i for i, r in enumerate(rows) if r[0] not in DROP]
    head = text[:text.index("static const")]
    out, table, total, cks, counts = [head.rstrip("\n"), ""], [], 0, 0, {}
    for n, i in enumerate(keep):
        name, snd, mid, ck = rows[i]
        s = arrs[("SND", snd)]
        out.append(re.sub(r"SND_\d+\[", f"SND_{n}[", s, count=1))
        total += int(re.search(r"\[(\d+)\]", s).group(1)) * (2 if "int16_t" in s else 1)
        cn = "0"
        if ck is not None:
            c = arrs[("CK", ck)]
            out.append(re.sub(r"CK_\d+\[", f"CK_{n}[", c, count=1))
            cks += int(re.search(r"\[(\d+)\]", c).group(1))
            cn = f"CK_{n}"
        table.append(f'    {{"{name}", SND_{n}, {mid}, {cn}}},')
        cat = re.search(r"CAT_([A-Z]+)", mid).group(1)
        counts[cat] = counts.get(cat, 0) + 1
    out += ["", "static const sound_t SOUNDS[] = {"] + table + ["};", f"#define NSOUNDS {len(table)}u", ""]
    open(hp, "w").write("\n".join(out))
    newmd = list(md)
    for n, i in enumerate(keep):
        newmd[mrows[i]] = re.sub(r"^\| \d+ \|", f"| {n + 1} |", md[mrows[i]])
    for i in sorted((j for j in range(len(rows)) if j not in keep), reverse=True):
        del newmd[mrows[i]]
    for k, l in enumerate(newmd):
        if re.match(r"^\d+ sounds, ", l):
            newmd[k] = f"{len(keep)} sounds, {total / 1024:.1f} KiB (and {cks} B of decoder states): " + \
                       ", ".join(f"{k2} {v}" for k2, v in counts.items()) + "."
    open(mp, "w").write("\n".join(newmd) + "\n")
    print(f"{len(keep)} sounds, {total} B + {cks} B of states: {counts}; out: {', '.join(n for n, *_ in rows if n in DROP)}")

if __name__ == "__main__":
    main(sys.argv)
