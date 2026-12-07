#!/usr/bin/env python3
"""Show which taxonomy rule a title matches:   python3 tools/explain.py "Geeta Govinda" "Vivekachudamani" """
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taxonomy as TX
from build_index import squash, split_title

for title in sys.argv[1:]:
    stem, ep, part = split_title(title)
    sq = squash(stem)
    wd = re.sub(r"[^a-z0-9]+", " ", stem.lower()).strip()
    for i, r in enumerate(TX.RULES):
        target = wd if r["mode"] == "w" else sq
        m = re.search(r["pattern"], target)
        if m:
            print("%-48s -> rule #%d  /%s/ matched '%s'  => %s > %s" % (title[:48], i, r["pattern"][:60], m.group(0), r["cat"], r["sub"]))
            break
    else:
        print("%-48s -> (no rule)" % title[:48])
