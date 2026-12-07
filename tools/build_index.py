#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build assets/lectures-data.json for the GIPA Live Events lecture index.

Input  (default: tools/data/):
    videos.tsv, streams.tsv       id \\t title \\t duration \\t views     (yt-dlp --flat-playlist output)
    playlists.tsv                 playlist-id \\t title \\t n
    pl/<playlist-id>.txt          playlist-id|||title|||video-id|||index
    meta/*.jsonl                  one JSON object per video (id,title,upload_date,duration,view_count,description,...)
Output:
    assets/lectures-data.json     loaded by lectures.html
    tools/out/*.txt               review reports (unclassified series, speaker clusters, ...)

Usage:  python3 tools/build_index.py [--data tools/data] [--out assets/lectures-data.json]
"""
import argparse
import collections
import datetime
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from taxonomy import *          # noqa
from speakers import *          # noqa
import speakers as SP
import taxonomy as TX

MONTHS = {m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
     "November", "December"], 1)}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
MONTHS["sept"] = 9


K_IND = {"ಅ": "a", "ಆ": "aa", "ಇ": "i", "ಈ": "ii", "ಉ": "u", "ಊ": "uu", "ಋ": "ru", "ಎ": "e", "ಏ": "ee", "ಐ": "ai",
         "ಒ": "o", "ಓ": "oo", "ಔ": "au"}
K_SIGN = {"ಾ": "aa", "ಿ": "i", "ೀ": "ii", "ು": "u", "ೂ": "uu", "ೃ": "ru", "ೆ": "e", "ೇ": "ee", "ೈ": "ai", "ೊ": "o",
          "ೋ": "oo", "ೌ": "au"}
K_CON = {"ಕ": "k", "ಖ": "kh", "ಗ": "g", "ಘ": "gh", "ಙ": "ng", "ಚ": "ch", "ಛ": "chh", "ಜ": "j", "ಝ": "jh", "ಞ": "ny",
         "ಟ": "t", "ಠ": "th", "ಡ": "d", "ಢ": "dh", "ಣ": "n", "ತ": "t", "ಥ": "th", "ದ": "d", "ಧ": "dh", "ನ": "n",
         "ಪ": "p", "ಫ": "ph", "ಬ": "b", "ಭ": "bh", "ಮ": "m", "ಯ": "y", "ರ": "r", "ಱ": "r", "ಲ": "l", "ವ": "v",
         "ಶ": "sh", "ಷ": "sh", "ಸ": "s", "ಹ": "h", "ಳ": "l", "ೞ": "l"}


def kn_to_roman(s):
    """Approximate Kannada-script -> Roman, so Kannada-titled videos can be matched by the Roman rules."""
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        nx = s[i + 1] if i + 1 < len(s) else ""
        if c in K_CON:
            out.append(K_CON[c])
            if nx in K_SIGN:
                out.append(K_SIGN[nx]); i += 1
            elif nx == "್":
                i += 1
            else:
                out.append("a")
        elif c in K_IND:
            out.append(K_IND[c])
        elif c == "ಂ":
            out.append("m" if nx in "ಪಫಬಭಮ" else "n")
        elif c == "ಃ":
            out.append("h")
        elif c in "಼್":
            pass
        else:
            out.append(c)
        i += 1
    return "".join(out)


def squash(s):
    if re.search(r"[\u0c80-\u0cff]", s):
        s = re.sub(r"(aa|ii|uu|ee|oo)", lambda m: m.group(1)[0], kn_to_roman(s).lower())
    s = s.lower()
    return re.sub(r"[^a-z0-9]", "", s)


# ---------------------------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------------------------
def split_cols(line):
    return re.split(r"\\t|\t", line.rstrip("\n"))


def load_flat(path):
    rows = {}
    if not os.path.exists(path):
        return rows
    for l in open(path, encoding="utf-8"):
        p = split_cols(l)
        if len(p) >= 4:
            rows[p[0]] = p
    return rows


def load_all(data):
    flat = {}
    flat.update(load_flat(os.path.join(data, "videos.tsv")))
    flat.update(load_flat(os.path.join(data, "streams.tsv")))
    playlists = {}
    vid2pl = collections.defaultdict(list)
    pl_files = glob.glob(os.path.join(data, "pl", "*.txt")) + glob.glob(os.path.join(data, "playlist_items.txt"))
    for f in pl_files:
        for l in open(f, encoding="utf-8"):
            p = l.rstrip("\n").split("|||")
            if len(p) < 4:
                continue
            playlists[p[0]] = p[1]
            vid2pl[p[2]].append((p[0], int(p[3]) if p[3].isdigit() else 0))
    meta = {}
    meta_files = glob.glob(os.path.join(data, "meta", "*.jsonl")) + glob.glob(os.path.join(data, "meta.jsonl"))
    for f in meta_files:
        for l in open(f, encoding="utf-8"):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            meta[d["id"]] = d
    return flat, playlists, vid2pl, meta


# ---------------------------------------------------------------------------------------------
# titles
# ---------------------------------------------------------------------------------------------
PART_RE = re.compile(r"\(?\s*\b(?:part|series)\s*[-–]?\s*(\d+)(?:\s*[-–&]\s*\d+)?\s*(?:live)?\s*\)?", re.I)
NAMA_RE = re.compile(r"\(\s*(?:Naama|Namma|Nama)\b[^)]*\)", re.I)


def split_title(t):
    """-> (stem, episode_label, part_number)"""
    s = NAMA_RE.sub(" ", t).strip()
    s = re.sub(r"^\s*(Day)\s*[-–]\s*[A-Za-z]\s*[-–]\s*(?=\d)", r"\1 - ", s, flags=re.I)   # "Day - D - 5/5" -> "Day - 5/5"
    ep = ""
    m = re.match(r"^\s*(?:Day|Dayv|Dya|Dat)\s*[-–]?\s*(\d+)\s*([A-Za-z]?)\s*(?:/\s*(\d+))?\s*[-–:]?\s*(.*)$", s, re.I)
    if m:
        ep = m.group(1) + m.group(2) + (("/" + m.group(3)) if m.group(3) else "")
        s = m.group(4)
    else:
        m = re.search(r"^(.*?)\s*[-–]?\s*\(?\s*(?:Day\s*[-–]?\s*)?(\d+)\s*(?:-\s*)?([A-Za-z]?)\s*[/\\\\]+\s*(\d+)\b.*$", s, re.I)
        if m:
            s = m.group(1)
            ep = m.group(2) + m.group(3) + "/" + m.group(4)
    s = re.sub(r"\(\s*live\s*\)", "", s, flags=re.I)
    part = 0
    pm = PART_RE.search(s)
    if pm:
        part = int(pm.group(1))
        s = (s[:pm.start()] + " " + s[pm.end():])
    # drop decorative quote marks but keep apostrophes inside words (Kalidasa's, Hon'ble)
    s = re.sub(r"(?<![A-Za-z])['‘’\"“”]|['‘’\"“”](?![A-Za-z])", " ", s)
    s = re.sub(r"\(\s*\)", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" -–:,")
    return s, ep, part


def parse_lecture_date(desc, title, upload):
    cands = []
    texts = [desc or "", title or ""]
    for tx in texts:
        for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?[\s\-]+([A-Za-z]{3,9})\.?,?\s+(\d{4})\b", tx):
            mo = MONTHS.get(m.group(2).lower())
            if mo:
                cands.append((int(m.group(3)), mo, int(m.group(1))))
        for m in re.finditer(r"\b(\d{1,2})[\./\-](\d{1,2})[\./\-](\d{4}|\d{2})\b", tx):
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if y < 100:
                y += 2000 if y < 40 else 1900
            if mo > 12 and d <= 12:
                d, mo = mo, d
            cands.append((y, mo, d))
    up = None
    if upload and len(upload) == 8 and upload.isdigit():
        up = (int(upload[:4]), int(upload[4:6]), int(upload[6:]))
    for y, mo, d in cands:
        try:
            dt = datetime.date(y, mo, d)
        except ValueError:
            continue
        if y < 1985 or (up and dt > datetime.date(*up) + datetime.timedelta(days=2)):
            continue
        return dt.isoformat()
    return ""


def iso_upload(u):
    if u and len(u) == 8 and u.isdigit():
        return "%s-%s-%s" % (u[:4], u[4:6], u[6:])
    return ""


# ---------------------------------------------------------------------------------------------
# main build
# ---------------------------------------------------------------------------------------------
ENGLISH_STOP = {"the", "of", "and", "in", "for", "to", "is", "on", "with", "from", "how", "what", "your", "our", "its",
                "an", "by", "are", "at", "as", "vis", "can", "we", "you", "it", "be", "not", "his", "her", "their",
                "this", "that", "or", "who", "why", "do", "does", "today", "life", "world"}
NAME_DATE_RE = re.compile(r"^(talk by\b.*|.*\b\d{1,2}\.\d{1,2}\.\d{4}\)?\s*)$", re.I)


DATE_IN_TITLE = re.compile(r"\(?\b\d{1,2}[.\-/]\d{1,2}[.\-/]\d{2,4}\b\)?")


def effective_title(title, desc):
    """For titles that are only 'Speaker - date', recover the topic from the description or the rest of the title."""
    if not NAME_DATE_RE.match(split_title(title)[0]):
        return title
    # 1. a first description line that is a topic (not a speaker statement / venue / date)
    for line in (desc or "").splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r"(?i)^(venue|phone|on\s*:|gokhale|gipa|bull temple|karnataka 560)", line):
            continue
        if SP.description_speaker2(line)[0] is None and 3 < len(line) < 120 and not DATE_IN_TITLE.fullmatch(line):
            return line
        break
    # 2. leftover segments of the title once speaker, date and 'Day n' are removed
    t = DATE_IN_TITLE.sub(" ", title)
    segs = [x.strip() for x in re.split(r"\s+[-–]\s+|^\s*Day\s*\d+\s*[-–]", t) if x.strip()]
    kept = [x for x in segs if not SP.looks_like_person(x) and not re.match(r"(?i)^day\b", x) and not re.match(r"(?i)^talk by\b", x)]
    return " - ".join(kept) if kept else title


def is_english(stem):
    words = re.findall(r"[A-Za-z']+", stem)
    return len(words) >= 2 and any(w.lower() in ENGLISH_STOP for w in words)


def classify(stem, topics, desc_text):
    """Return rule dict (or None) for a series."""
    if NAME_DATE_RE.match(stem):
        return TX.R("", TX.C_OTH, "Talks (topic not stated in title)"), "name-date"
    sq_stem = squash(stem)
    wd_stem = re.sub(r"[^a-z0-9]+", " ", stem.lower()).strip()
    for r in TX.RULES:
        target = wd_stem if r["mode"] == "w" else sq_stem
        if re.search(r["pattern"], target):
            return r, "stem"
    for tp in topics:
        sq = squash(tp)
        wd = re.sub(r"[^a-z0-9]+", " ", tp.lower()).strip()
        for r in TX.RULES:
            target = wd if r["mode"] == "w" else sq
            if re.search(r["pattern"], target):
                return r, "playlist"
    return None, ""


def fallback_class(stem, topics, desc_text):
    blob = " ".join([stem] + topics + [desc_text[:400]]).lower()
    for pat, cat, sub in TX.FALLBACKS:
        if re.search(pat, blob):
            return dict(cat=cat, sub=sub, work=None, about=(), tags=())
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "assets", "lectures-data.json"))
    args = ap.parse_args()
    outdir = os.path.join(HERE, "out")
    os.makedirs(outdir, exist_ok=True)

    flat, playlists, vid2pl, meta = load_all(args.data)
    print("videos %d | with metadata %d | playlists %d" % (len(flat), len(meta), len(playlists)))

    # ---- per-video records ----
    vids = []
    upcoming = 0
    for vid, row in flat.items():
        m = meta.get(vid, {})
        # scheduled live events that have not aired yet have no duration and nothing to watch: skip them
        if m.get("live_status") in ("is_upcoming", "is_live") or (not m and not str(row[2]).replace(".", "").isdigit()):
            upcoming += 1
            continue
        title = m.get("title") or row[1]
        desc = m.get("description") or ""
        stem, ep, part = split_title(effective_title(title, desc))
        try:
            dur = int(float(m.get("duration") or row[2] or 0))
        except ValueError:
            dur = 0
        # the channel listing is re-read on every refresh, so its view count is fresher than the saved details
        if row[3].isdigit():
            views = int(row[3])
        else:
            views = m.get("view_count") or 0
        upload = iso_upload(m.get("upload_date"))
        ld = parse_lecture_date(desc, title, m.get("upload_date"))
        pls = sorted(set(vid2pl.get(vid, [])), key=lambda x: (x[1], x[0]))
        vids.append(dict(id=vid, title=title, stem=stem, ep=ep, part=part, dur=dur, views=views or 0, upload=upload, ld=ld,
                         desc=desc, pl=[p for p, _ in pls]))

    # ---- speakers: phase 1, observe every raw spelling that carries an honorific ----
    reg = SP.SpeakerRegistry()
    pl_topic, pl_people = {}, {}
    for pid, title in playlists.items():
        topic, spk = SP.playlist_speaker(title)
        pl_topic[pid] = topic
        if spk:
            tentative = spk.startswith("::")
            people = SP.split_people(spk[2:] if tentative else spk)
            pl_people[pid] = (tentative, people)
            if not tentative:
                for p in people:
                    reg.observe(p)
        else:
            pl_people[pid] = (False, [])
    for v in vids:
        ds, explicit = SP.description_speaker2(v["desc"])
        v["_dpeople"] = SP.split_people(ds) if ds else []
        v["_dexplicit"] = explicit
        for p in v["_dpeople"]:
            if SP.TOPIC_WORDS.search(p) and not SP.START_RE.search(p):
                continue
            if SP.START_RE.search(p) or (explicit and SP.plausible_name(p)):
                reg.observe(p)
        # speaker embedded in the title itself (last resort): "Topic - Swami X (11.09.22)", "Dr. X - 2.3.2020"
        t2 = DATE_IN_TITLE.sub(" ", v["title"])
        t2 = re.sub(r"(?i)^talk by\s+", "", t2)
        topic, spk = SP.playlist_speaker(t2)
        names = []
        if spk and not spk.startswith("::"):
            names = SP.split_people(re.split(r"\s+-\s+", spk)[0])
        elif not spk and SP.looks_like_person(t2) and len(t2.split()) <= 7:
            names = SP.split_people(t2)
        v["_tpeople"] = [n for n in names if SP.plausible_name(n)]
        for n in v["_tpeople"]:
            reg.observe(n)
    # A video can sit in several playlists (some of them mis-filed). Prefer the playlist whose topic matches
    # the video's own title; ties keep the (index, id) order, so the result is the same on every build.
    for v in vids:
        sq = squash(v["stem"])

        def pl_rank(pid, sq=sq):
            t = squash(pl_topic.get(pid) or "")
            return 0 if (t and sq and (t in sq or sq in t)) else 1
        v["pl"] = sorted(v["pl"], key=pl_rank)
    reg.finalize()

    # phase 2: resolve to cluster ids
    pl_speakers = {}
    for pid, (tentative, people) in pl_people.items():
        ids = []
        for p in people:
            cid = reg.lookup(p)
            if cid is None:
                continue
            if tentative and len(SP.strip_honorifics(p)) < 2:
                continue
            if cid not in ids:
                ids.append(cid)
        pl_speakers[pid] = ids

    dropped = collections.Counter()
    for v in vids:
        keys = []
        for pid in v["pl"]:
            if pl_speakers.get(pid):
                keys = pl_speakers[pid]
                break
        src = "playlist" if keys else ""
        if not keys:
            for p in v["_dpeople"]:
                cid = reg.lookup(p)
                if cid is not None and cid not in keys:
                    keys.append(cid)
                elif cid is None:
                    dropped[p] += 1
            if keys:
                src = "description"
        if not keys:
            for p in v["_tpeople"]:
                cid = reg.lookup(p)
                if cid is not None and cid not in keys:
                    keys.append(cid)
            if keys:
                src = "title"
        v["spk"] = keys
        v["spk_src"] = src
    print("skipped %d upcoming (not yet aired) events" % upcoming)
    print("speaker from playlist: %d | from description: %d | none: %d" % (
        sum(1 for v in vids if v["spk_src"] == "playlist"), sum(1 for v in vids if v["spk_src"] == "description"),
        sum(1 for v in vids if not v["spk"])))

    # ---- series grouping ----
    groups = collections.OrderedDict()
    for v in vids:
        key = (squash(v["stem"]) or v["id"], tuple(sorted(set(v["spk"]))))
        groups.setdefault(key, []).append(v)

    series = []
    unclassified = []
    for (sq, spk_keys), items in groups.items():
        # display stem = most common raw stem
        cnt = collections.Counter(i["stem"] for i in items)
        stem = cnt.most_common(1)[0][0]
        topics = []
        for i in items:
            for pid in i["pl"]:
                tp = pl_topic.get(pid)
                if tp and tp not in topics:
                    topics.append(tp)
        desc_text = " ".join(i["desc"] for i in items[:2])
        rule, src = classify(stem, topics[:4], desc_text)
        if rule is None:
            rule = fallback_class(stem, topics[:4], desc_text)
            src = "fallback"
        if rule is None:
            names = " ".join(reg.clusters[k]["display"] for k in spk_keys)
            if re.search(r"(?i)justice", names):
                rule = dict(cat=TX.C_POL, sub="Law, Judiciary & Governance", work=None, about=(), tags=())
                src = "speaker"
            elif re.search(r"(?i)swami|paramapoojya|swamiji|maharaj", names):
                rule = dict(cat=TX.C_SAI, sub="Spiritual Discourses", work=None, about=(), tags=())
                src = "speaker"
            elif is_english(stem):
                rule = dict(cat=TX.C_POL, sub="Society, Education & Ideas", work=None, about=(), tags=())
                src = "english"
        if rule is None:
            rule = dict(cat=TX.C_OTH, sub="Miscellaneous", work=None, about=(), tags=())
            src = "none"
            unclassified.append((len(items), stem, [reg.clusters[k]["display"] for k in spk_keys]))
        about = list(rule["about"])
        sq_all = squash(stem + " " + " ".join(topics[:2]))
        for pat, name in TX.PERSONS:
            if re.search(pat, sq_all) and name not in about:
                about.append(name)
        # sort episodes
        def ep_key(i):
            m = re.match(r"(\d+)([A-Za-z]?)", i["ep"] or "")
            n = (int(m.group(1)), m.group(2)) if m else (10 ** 6, "")
            return (i["part"], n, i["ld"] or i["upload"])
        items = sorted(items, key=ep_key)
        total = sum(i["dur"] for i in items)
        lds = [i["ld"] for i in items if i["ld"]]
        ups = [i["upload"] for i in items if i["upload"]]
        series.append(dict(
            stem=stem, spk=list(spk_keys), cat=rule["cat"], sub=rule["sub"], work=rule["work"], about=about,
            tags=list(rule["tags"]), items=items, total=total,
            ld0=min(lds) if lds else "", ld1=max(lds) if lds else "", up1=max(ups) if ups else "",
            views=sum(i["views"] for i in items), src=src))

    # ---- format ----
    for s in series:
        n = len(s["items"])
        if s["cat"] == TX.C_MUS:
            s["fmt"] = "Concert / Music talk"
        elif s["cat"] in (TX.C_PER, TX.C_AVA):
            s["fmt"] = "Performance"
        elif s["cat"] == TX.C_EVT:
            s["fmt"] = "Event / Book launch"
        else:
            s["fmt"] = "Lecture series" if n > 1 else "Single lecture"

    # ---- index tables ----
    def idx_table(values):
        order = collections.Counter(values)
        names = [n for n, _ in sorted(order.items(), key=lambda x: (-x[1], x[0].lower()))]
        return names, {n: i for i, n in enumerate(names)}

    spk_count = collections.Counter()
    for s in series:
        for k in s["spk"]:
            spk_count[reg.clusters[k]["display"]] += len(s["items"])
    speaker_names = [n for n, _ in sorted(spk_count.items(), key=lambda x: (-x[1], x[0].lower()))]
    spk_idx = {n: i for i, n in enumerate(speaker_names)}
    about_count = collections.Counter()
    work_count = collections.Counter()
    tag_count = collections.Counter()
    for s in series:
        for a in s["about"]:
            about_count[a] += len(s["items"])
        if s["work"]:
            work_count[s["work"]] += len(s["items"])
        for t in s["tags"]:
            tag_count[t] += len(s["items"])
    about_names = [n for n, _ in sorted(about_count.items(), key=lambda x: (-x[1], x[0].lower()))]
    work_names = [n for n, _ in sorted(work_count.items(), key=lambda x: (-x[1], x[0].lower()))]
    tag_names = [n for n, _ in sorted(tag_count.items(), key=lambda x: (-x[1], x[0].lower()))]
    a_idx = {n: i for i, n in enumerate(about_names)}
    w_idx = {n: i for i, n in enumerate(work_names)}
    t_idx = {n: i for i, n in enumerate(tag_names)}

    subs_by_cat = collections.defaultdict(collections.Counter)
    for s in series:
        subs_by_cat[s["cat"]][s["sub"]] += len(s["items"])
    cats = []
    for c in TX.CATEGORY_ORDER:
        if c in subs_by_cat:
            cats.append(dict(name=c, subs=[n for n, _ in sorted(subs_by_cat[c].items(), key=lambda x: (-x[1], x[0]))]))

    # sort series: most recent first by lecture date else upload
    series.sort(key=lambda s: (s["ld1"] or s["up1"] or "0000"), reverse=True)

    out_series = []
    for s in series:
        out_series.append({
            "t": s["stem"],
            "s": [spk_idx[reg.clusters[k]["display"]] for k in s["spk"]],
            "c": [c["name"] for c in cats].index(s["cat"]),
            "u": s["sub"],
            "w": w_idx[s["work"]] if s["work"] else -1,
            "a": [a_idx[a] for a in s["about"]],
            "g": [t_idx[t] for t in s["tags"]],
            "f": s["fmt"],
            "m": round(s["total"] / 60),
            "v": s["views"],
            "l0": s["ld0"], "l1": s["ld1"], "u1": s["up1"],
            "d": [[i["id"], i["title"], round(i["dur"] / 60), i["ld"], i["upload"], i["views"]] for i in s["items"]],
        })

    total_secs = sum(s["total"] for s in series)
    data = {
        "generated": datetime.date.today().isoformat(),
        "channel": {"name": "GIPA Live Events", "url": "https://www.youtube.com/@GIPALiveEvents"},
        "totals": {"videos": len(vids), "series": len(series), "hours": round(total_secs / 3600),
                   "speakers": len(speaker_names)},
        "cats": cats,
        "speakers": speaker_names,
        "about": about_names,
        "works": work_names,
        "tags": tag_names,
        "series": out_series,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote %s  (%.1f KB)" % (args.out, os.path.getsize(args.out) / 1024))

    # small summary for the home page teaser (so it need not download the whole index)
    cat_n, spk_n, about_n = collections.Counter(), collections.Counter(), collections.Counter()
    for s in out_series:
        n = len(s["d"])
        cat_n[s["c"]] += n
        for i in s["s"]:
            spk_n[i] += n
        for i in s["a"]:
            about_n[i] += n
    summary = {
        "generated": data["generated"], "totals": data["totals"],
        "cats": [{"name": c["name"], "n": cat_n[i]} for i, c in enumerate(cats)],
        "speakers": [{"name": speaker_names[i], "n": n} for i, n in spk_n.most_common(8)],
        "about": [{"name": about_names[i], "n": n} for i, n in about_n.most_common(8)],
    }
    spath = os.path.join(os.path.dirname(os.path.abspath(args.out)), "lectures-summary.json")
    with open(spath, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote %s  (%.1f KB)" % (spath, os.path.getsize(spath) / 1024))

    # ---- reports ----
    with open(os.path.join(outdir, "unclassified.txt"), "w", encoding="utf-8") as f:
        f.write("# Series that matched no taxonomy rule (add rules to tools/taxonomy.py)\n")
        for n, stem, spk in sorted(unclassified, key=lambda x: -x[0]):
            f.write("%3d  %s   [%s]\n" % (n, stem, "; ".join(spk)))
    with open(os.path.join(outdir, "speakers.txt"), "w", encoding="utf-8") as f:
        f.write("# canonical speaker  <-  raw spellings   (videos)\n")
        disp2c = collections.defaultdict(list)
        for c in reg.clusters:
            disp2c[c["display"]].append(c)
        for n in speaker_names:
            raws = []
            for c in disp2c[n]:
                raws += ["%s x%d" % (r, k) for r, k in c["raws"].most_common()]
            f.write("%5d  %s   <-  %s\n" % (spk_count[n], n, " | ".join(raws)))
    with open(os.path.join(outdir, "dropped_speakers.txt"), "w", encoding="utf-8") as f:
        f.write("# speaker strings found in descriptions but not accepted (no honorific, unknown person)\n")
        for p, k in dropped.most_common():
            f.write("%4d  %s\n" % (k, p))
    with open(os.path.join(outdir, "summary.txt"), "w", encoding="utf-8") as f:
        f.write("Categories (videos)\n")
        for c in cats:
            tot = sum(subs_by_cat[c["name"]].values())
            f.write("%5d  %s\n" % (tot, c["name"]))
            for sname in c["subs"]:
                f.write("         %5d  %s\n" % (subs_by_cat[c["name"]][sname], sname))
    print("unclassified series: %d (%d videos)" % (len(unclassified), sum(n for n, _, _ in unclassified)))
    print("speakers: %d | about: %d | works: %d | tags: %d" % (len(speaker_names), len(about_names), len(work_names), len(tag_names)))
    nospk = sum(1 for v in vids if not v["spk"])
    print("videos without speaker: %d" % nospk)


if __name__ == "__main__":
    main()
