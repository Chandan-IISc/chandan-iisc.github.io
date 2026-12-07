# -*- coding: utf-8 -*-
"""Speaker-name extraction and canonicalisation for GIPA lecture titles / descriptions."""
import re
import unicodedata
from collections import Counter, defaultdict

HONORIFICS = {
    "sri", "shri", "smt", "shrimati", "srimati", "mrs", "mr", "ms", "dr", "prof", "professor", "vidwan", "vidvan",
    "vidushi", "pandit", "pandith", "pt", "paramapoojya", "parmapoojya", "paramapujya", "poojya", "swami", "swamy",
    "swamiji", "srimath", "srimat", "sangeetakalaratna", "sangeeta", "kalaratna", "mahamahopadhyaya",
    "vidyavachaspati", "nadoja", "shatavadhani", "satavadhani", "shatavdhani", "shavatadhani", "ashtavadhani",
    "avadhani", "justice", "rev", "sadguru", "acharya", "mm", "maha", "mahamahopadhyay", "shatavadhanai",
    "veda", "brahma", "sri.", "sangeethakalaratna", "kalanidhi", "vainika", "shikhamani", "vainikashikhamani",
    "astavadhani", "shatavadahani", "shtavadhani", "astavadhanai", "kumari", "miss", "pro", "kalasri", "karnataka",
    "vidyabhushana", "hon'ble", "honble", "avadani", "poojyashri", "maharaj", "ustaad", "ustad", "kalaimamani",
    "nyayamurthy", "chi", "adv", "pra",
}
# honorific *tokens* that start a person-name inside a longer string
START_TOKENS = [
    "Sri", "Shri", "Smt", "Mrs", "Dr", "Prof", "Vidwan", "Vidushi", "Pandit", "Pandith", "Shatavadhani", "Satavadhani",
    "Paramapoojya", "Parmapoojya", "Swami", "Swamy", "Vidyavachaspati", "Mahamahopadhyaya", "Sangeeta", "Nadoja",
    "Ashtavadhani", "Astavadhani", "Justice", "Rev", "Kumari", "Miss", "Hon'ble", "Mr", "Ustaad", "Ustad",
    "Kalaimamani", "Nyayamurthy", "Kalasri", "Chi", "Adv",
]
START_RE = re.compile(r"(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(START_TOKENS), re.I)

# Manual aliases: canonical key (skeleton) -> display name.  Add here when auto-merge needs help.
DISPLAY_OVERRIDES = {
    "Shatavadhani Dr. R. Ganesh": "Shatavadhani Dr. R. Ganesh",
}
# skeleton alias map: any skeleton on the left is merged into the skeleton on the right
SKELETON_ALIASES = {
}


# ---- manual curation (edit freely) -------------------------------------------------------------
# Spellings that are really the same person but too different for the automatic matcher:
NAME_ALIASES_RAW = {
    "Sri Chakravarti Soolibele": "Sri Chakravarthy Sulibele",
    "Parapamapoojya Swami Mangalanathanandaji Maharaj": "Paramapoojya Swami Mangalanathanandaji Maharaj",
    "Vidwan Chadrashekara Kedilaya Party": "Vidwan Chandrashekhara Kedilaya",
    "Charamurthy": "Paramapoojya Shivanubhava Charamurthy Shivarudra Mahaswamiji",
    "Parama Poojya Charamurthy": "Paramapoojya Shivanubhava Charamurthy Shivarudra Mahaswamiji",
    "Paramapoojya Sivanubhava Charamurthy Shivarudra Mahaswamy": "Paramapoojya Shivanubhava Charamurthy Shivarudra Mahaswamiji",
    "Sri Sri Shivarudramahaswamigalu": "Paramapoojya Shivanubhava Charamurthy Shivarudra Mahaswamiji",
    "Shivanubhava Charamurti": "Paramapoojya Shivanubhava Charamurthy Shivarudra Mahaswamiji",
    "Vidwan Bode Abhiram": "Vidwan Abhiram Bode",
    "Dr. Na. Geethacharya": "Dr. N. Geethacharya",
    "Dr. Rajendra P. Joshi": "Dr. R. P. Joshi",
    "Vidwan Ananta Hegade": "Vidwan Ananth Hegade Dantalige",
    "Vidwan Diwakar Hegade Kerehonda": "Vidwan Diwakar Hegade",
    "Dr. A. Ramaswamy": "Dr. A. Ramaswamy Iyengar",
    "S. R. Ramaswamy. Shatavadhani Dr. R. Ganesh": "Shatavadhani Dr. R. Ganesh",
    "Shatavadhani Dr. R. Ganesh Chandana": "Shatavadhani Dr. R. Ganesh",
    "Shatavadhani Dr. R. Ganesh Shashikiran": "Shatavadhani Dr. R. Ganesh",
    "Vyakhyana: Shatavadhani Dr. R. Ganesh": "Shatavadhani Dr. R. Ganesh",
}
# Strings that look like names to the parser but are topic words, honorifics alone, or organisations:
NOT_PEOPLE_RAW = ["Pandit", "Pandith", "Gamaka", "Haadigallu", "Haridasa", "Padekallu", "Sangadigaru", "Sanmanya",
                  "Satavadahani", "Sri S.", "Sri Ramakrishna Vachanaveda", "Ninad Sangeeta Sagar Foundation"]


def _akey(s):
    return re.sub(r"[^a-z]", "", s.lower())


NAME_ALIASES = {_akey(k): v for k, v in NAME_ALIASES_RAW.items()}
NOT_PEOPLE = {_akey(x) for x in NOT_PEOPLE_RAW}


def clean_name(s):
    s = _clean_name(s)
    k = _akey(s)
    if k in NOT_PEOPLE:
        return ""
    return NAME_ALIASES.get(k, s)


def _clean_name(s):
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"\.(?=[A-Za-z])", ". ", s)       # Dr.R.Ganesh -> Dr. R. Ganesh
    s = re.sub(r"\s*\.\s*(?=\.)", ".", s)
    s = s.replace("’", "'")
    s = re.sub(r"[\(\)\[\]]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" ,;:-–—.")
    # normalise some common spelling variants of titles
    s = re.sub(r"\b(Satavadhani|Shatavdhani|Shavatadhani|Shatavadhanai|Shatavadahani|Shtavadhani|Shatavadani)\b", "Shatavadhani", s, flags=re.I)
    s = re.sub(r"\bSmt\.?(?=\s)", "Smt.", s)
    s = re.sub(r"\bSwamy\b", "Swami", s)
    return s


def strip_honorifics(s):
    toks = re.split(r"[\s.]+", s)
    out = [t for t in toks if t and t.lower().strip(".") not in HONORIFICS]
    return out


def skeleton(name):
    toks = strip_honorifics(name)
    toks = [t for t in toks if len(re.sub(r"[^A-Za-z]", "", t)) > 1]   # drop initials
    s = "".join(toks).lower()
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"[aeiouyhw]", "", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    return SKELETON_ALIASES.get(s, s)


SEP_RE = re.compile(r"\s*(?:,|;|&|\band\b|\bmattu\b|\bwith\b|\bhagu\b|\bhaagu\b|/|\+)\s*", re.I)


def split_people(s):
    """Split a speaker string into individual people."""
    s = clean_name(s)
    if not s:
        return []
    # break before an honorific that follows a plain name token:  "Keshavamurthy Dr. Mattur Krishnamurthy"
    def _brk(m):
        prev = re.findall(r"[A-Za-z]+", s[:m.start()])
        if prev and prev[-1].lower() in HONORIFICS:
            return m.group(0)
        return " , "
    s = re.sub(r"(?<=[a-z])\s+(?=(?:Dr|Sri|Smt|Prof|Vidwan|Vidushi|Pandit|Pandith)\b)", _brk, s)
    parts = [p.strip(" ,;:-–.") for p in SEP_RE.split(s)]
    parts = [p for p in parts if p]
    # re-attach surnames like "Dr Ramachandra Bhat, Kotemane" (single token with no honorific after an honorific'd name)
    merged = []
    for p in parts:
        if merged and len(p.split()) == 1 and not START_RE.search(p) and re.match(r"^[A-Z][a-z]+$", p) \
                and len(strip_honorifics(merged[-1])) == 2:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    return merged


NOT_PERSON = re.compile(r"(?i)^(part|series|live|day|book|karyakrama|sandesha|samarambha|yoga|dharma|vedanta|technologies|"
                        r"the|of|and|in|a|by|on|at|for)\b")
TOPIC_WORDS = re.compile(
    r"(?i)\b(mattu|avara|avarige|galu|ramayana|bharata|upanishat|geete|kavya|sahitya|sangeeta|karyakrama|samarambha|"
    r"lokarpane|vyakhyana|prastuti|parichaya|vihara|kritigalu|krutigalu|nataka|shastra|stotra|darshana|itihasa|"
    r"maharshi|kanda\b|vachana|leela|vaibhava)")


def looks_like_person(seg):
    seg = seg.strip()
    if not seg:
        return False
    if TOPIC_WORDS.search(seg) and not re.match(r"(?i)^(shatavadhani|satavadhani|vidwan|dr|prof|sri|smt|paramapoojya)\b", seg):
        return False
    if re.search(r"(?i)\b(part|series)\s*-?\s*\d", seg) and len(seg.split()) <= 3:
        return False
    return bool(START_RE.search(seg))


def playlist_speaker(title):
    """Return (topic, speaker_string or None) from a playlist title."""
    t = title.strip()
    t = re.sub(r"\(\s*[^)]*\b(part|series|live)\b[^)]*\)", " ", t, flags=re.I)
    t = re.sub(r"\(\s*\d+\s*\)", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    # 'by X' form
    m = re.search(r"\s[-–=]?\s*\bby\b\s+(.+)$", t, flags=re.I)
    if m and (looks_like_person(m.group(1)) or len(m.group(1).split()) <= 8):
        return t[:m.start()].strip(" -–="), m.group(1)
    segs = re.split(r"\s*[-–=]\s*", t)
    segs = [x for x in segs if x.strip()]
    if len(segs) >= 2:
        last = segs[-1].strip()
        if looks_like_person(last):
            return " - ".join(segs[:-1]), last
        # speaker in the middle, e.g.  "Topic - Dr X - (Part-4)"  (parentheticals already stripped)
        for j in range(len(segs) - 1, 0, -1):
            if looks_like_person(segs[j]):
                return " - ".join(segs[:j]), segs[j]
        # last segment has no honorific: return it as a *tentative* speaker ("::" prefix);
        # the caller only accepts it if it matches a speaker already seen with an honorific.
        return " - ".join(segs[:-1]), "::" + last
    # no dash: trailing honorific run
    m = None
    for mm in START_RE.finditer(t):
        # honorific token must not be the first token of a topic like 'Sri Hanuman Chalisa'
        if mm.start() > 0:
            m = mm
            break
    if m:
        tail = t[m.start():]
        if len(tail.split()) <= 6 and not TOPIC_WORDS.search(tail):
            return t[:m.start()].strip(" -–="), tail
    return t, None


DESC_PATTERNS = [
    re.compile(r"^(?:lecture\s*series|lecture|talk|discourse|series|concert|programme|program|presentation|"
               r"vocal|performance|speech|address)\s*(?:by|:)\s*(?P<s>.+)$", re.I),
    re.compile(r"^(?:by|speaker\s*:|speakers?\s*-)\s*(?P<s>.+)$", re.I),
    re.compile(r"^(?P<s>.+?)\s+(?:on|dated)\s+\d{1,2}[\.\-/]\d{1,2}[\.\-/]\d{2,4}.*$", re.I),
    re.compile(r"^(?P<s>.+?)\s+on\s+\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+\s+\d{4}.*$", re.I),
]


PARTY_RE = re.compile(r"(?i)\s*(?:,|&|\band\b|\bmattu\b|\bhagu\b|\bhaagu\b)?\s*\b(?:sangadigaru|sangadigalu|party|team|troupe|group|"
                      r"shishyavrunda\w*|shishyaru|associates|tanda)\b.*$")


def plausible_name(p):
    """A string that looks like a person's name (used for explicit 'Lecture by X' statements)."""
    p = p.strip()
    if not p or len(p) > 70 or re.search(r"[0-9:/]", p):
        return False
    toks = [t for t in re.split(r"[\s]+", p) if t]
    if not 1 <= len(toks) <= 8:
        return False
    if TOPIC_WORDS.search(p) and not START_RE.search(p):
        return False
    core = strip_honorifics(p)
    if not core:
        return False
    if len(core) == 1 and not START_RE.search(p):
        return False
    return all(re.match(r"^[A-Za-z][A-Za-z.'’\-]*$", t) for t in toks)


def description_speaker2(desc):
    """-> (speaker_string, explicit) ; explicit=True for 'Lecture by X' / 'by X' forms."""
    if not desc:
        return None, False
    for line in desc.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r"(?i)^(venue|phone|on\s*:|gokhale|gipa|bull temple|karnataka 560)", line):
            continue
        for i, pat in enumerate(DESC_PATTERNS):
            m = pat.match(line)
            if m:
                sp = m.group("s").strip()
                sp = re.sub(r"\s*\(.*?\)\s*$", "", sp)
                sp = PARTY_RE.sub("", sp).strip(" ,;:-")
                if 0 < len(sp) < 140:
                    return sp, i < 2
        break
    return None, False


def description_speaker(desc):
    return description_speaker2(desc)[0]


def core_and_initials(name):
    toks = [t for t in re.split(r"[\s.]+", name) if t and t.lower().strip(".") not in HONORIFICS]
    toks = [re.sub(r"[^a-z]", "", t.lower()) for t in toks]
    toks = [t for t in toks if t]
    inits = frozenset(t for t in toks if len(t) == 1)
    core = "".join(t for t in toks if len(t) > 1)
    return core, inits


def _fuzzy_core(a, b):
    from difflib import SequenceMatcher
    if not a or not b or a[0] != b[0]:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def compatible(n1, n2, thr=0.86):
    """Same person? Cores must be similar and, if both have initials, the initials must agree."""
    c1, i1 = core_and_initials(n1)
    c2, i2 = core_and_initials(n2)
    if not c1 or not c2:
        return False
    if i1 and i2 and i1 != i2:
        return False
    return _fuzzy_core(c1, c2) >= thr


DOTTED = {"dr", "prof", "smt", "mr", "mrs", "ms", "pt", "rev", "adv"}
SMALL = {"of", "and", "mattu"}


def prettify(name):
    """Consistent display: 'Dr R Ganesh' -> 'Dr. R. Ganesh', initials dotted, words capitalised."""
    out = []
    for t in name.split():
        low = t.lower().strip(".")
        if low in DOTTED:
            out.append(low.capitalize() + ".")
        elif len(low) == 1 and low.isalpha():
            out.append(low.upper() + ".")
        elif re.fullmatch(r"(?:[A-Za-z]\.)+", t):
            out.append(t.upper())
        elif t.islower() and low not in SMALL:
            out.append(t.capitalize())
        elif t.isupper() and len(t) > 3:
            out.append(t.capitalize())
        else:
            out.append(t)
    s = " ".join(out)
    s = re.sub(r"\bHon'Ble\b", "Hon'ble", s)
    return s


class SpeakerRegistry:
    """Observe raw names, then cluster them into one canonical person each."""

    def __init__(self):
        self.counts = Counter()
        self.clusters = []          # list of {"canon": str, "raws": Counter}
        self._map = {}

    def observe(self, name):
        name = clean_name(name)
        if name and len(name) >= 3:
            self.counts[name] += 1
        return name

    def finalize(self):
        for name, n in sorted(self.counts.items(), key=lambda x: (-x[1], x[0])):
            placed = False
            for ci, c in enumerate(self.clusters):
                if compatible(name, c["canon"]):
                    c["raws"][name] += n
                    self._map[name] = ci
                    placed = True
                    break
            if not placed:
                self.clusters.append({"canon": name, "raws": Counter({name: n})})
                self._map[name] = len(self.clusters) - 1
        for c in self.clusters:
            c["display"] = self._display(c["raws"])

    def lookup(self, name, create=False):
        """cluster id for a raw name (exact or fuzzy); None if unknown."""
        name = clean_name(name)
        if name in self._map:
            return self._map[name]
        for ci, c in enumerate(self.clusters):
            if compatible(name, c["canon"]):
                self._map[name] = ci
                return ci
        return None

    @staticmethod
    def _display(c):
        def score(item):
            name, n = item
            bonus = 0
            if re.search(r"\.\S", name):
                bonus -= 2
            if START_RE.match(name):
                bonus += 1
            return (n + bonus, len(name))
        best = max(c.items(), key=score)[0]
        best = prettify(best)
        return DISPLAY_OVERRIDES.get(best, best)
