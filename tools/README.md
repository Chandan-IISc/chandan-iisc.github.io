# Lecture Library: how it is built and how to refresh it

The Lecture Library (`lectures.html`) is a static page. Nothing runs on a server: GitHub Pages
only serves four files, and the page filters everything in the visitor's browser.

```
lectures.html               the page
assets/lectures.css         its styling (reuses the colours of assets/style.css)
assets/lectures.js          search and filters
assets/lectures-data.json   the index: every series, lecture, speaker, topic and tag
```

Everything inside `tools/` is only needed when you want to rebuild the index. You do not have to upload it.

## Refreshing when the channel gets new lectures

1. Install yt-dlp once: `pip install yt-dlp` (or `brew install yt-dlp` if you use Homebrew).
2. From this folder's parent, run:

   ```bash
   bash tools/fetch_channel.sh
   ```

   It lists the channel, reads every playlist, fetches details only for videos it has not seen
   before, and rebuilds `assets/lectures-data.json`. The first run on an empty `tools/data/` takes
   a long time (thousands of videos); later runs take minutes.
3. Upload the new `assets/lectures-data.json` (the other files do not change).

To rebuild from the data already in `tools/data/` without touching the network:

```bash
python3 tools/build_index.py
```

## How the metadata is worked out

| Field | Source |
| --- | --- |
| Speaker | Playlist titles of the form "Series - Speaker" (about 90% of videos), then the video description ("Lecture Series by …", "… on 12 May"), then the title itself. Different spellings of one person are merged automatically. |
| Series and episodes | Titles are stripped of "Part 3", "Day 2", "5/12" and similar, and videos with the same stem and speaker are grouped. |
| Topic and sub-topic | Rules in `taxonomy.py`, matched against the title, then the playlist title, then speaker-based fallbacks. First rule that matches wins. |
| Kavi / author / person | The `about` list on each rule (for example Kalidasa, Kuvempu, D. V. Gundappa). |
| Kavya / text | The `work` field on each rule (for example Raghuvamsha, Kumaravyasa Bharata). |
| Lecture date | Parsed from the description or title when present; otherwise the upload date. |

The YouTube "language" field is not used: it is wrong for many of these videos.

## Fixing a wrong or missing tag

Classification and speaker names are rule-based, so a few videos will be filed wrongly. Fix them
by editing a rule, never the JSON.

* **See what happened to a title:** `python3 tools/explain.py "Title as shown on YouTube"` prints the rule that matched.
* **Add or change a topic, author or text:** edit `tools/taxonomy.py`. Rules are `R(pattern, category, sub-topic, work, about, tags)`.
  The pattern is matched against the title with spaces, dots and case removed (so write `raghuvamsha`, not `Raghuvamsha`).
  Rules near the top of `EXTRA_FIRST` win over everything below.
* **Merge two spellings of one speaker, or drop a name that is not a person:** edit `NAME_ALIASES_RAW` or
  `NOT_PEOPLE_RAW` at the top of `tools/speakers.py`.
* Rebuild with `python3 tools/build_index.py`, then check:
  * `tools/out/unclassified.txt`: series that matched no rule (they appear under "Other Talks").
  * `tools/out/speakers.txt`: every speaker with the spellings merged into it.
  * `tools/out/summary.txt`: videos per topic and sub-topic.

## What is in tools/

| File | Purpose |
| --- | --- |
| `fetch_channel.sh` | downloads the channel data and rebuilds |
| `build_index.py` | parses titles, speakers and dates, groups series, writes the JSON |
| `taxonomy.py` | topic, sub-topic, author, text and tag rules |
| `speakers.py` | speaker extraction, spelling merge, manual aliases |
| `explain.py` | shows which rule matched a given title |
| `data/` | raw yt-dlp output the index was built from |
| `out/` | review reports from the last build |
