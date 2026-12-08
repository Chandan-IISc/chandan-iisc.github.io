# chandan-iisc.github.io

Personal website of Chandan, PhD scholar, Electrical Engineering, IISc.

Plain HTML, CSS and a little JavaScript, with no build step. GitHub Pages serves the files as they are.
The look is a morning sky: a light-blue page with white tiles, a sunrise over misty hills in the banner, and the orange and gold of the rising sun for accents. There is a single light theme (no dark mode).

## Structure

- `index.html`: Home, in this order: About me (with a journey timeline), Research and teaching, Lecture Library, contact
- `teaching.html`: all TA-ships, with course details from the NPTEL pages
- `publications.html`: papers (from the CV and Google Scholar)
- `lectures.html`: the Lecture Library, a searchable index of the GIPA Live Events lectures
- `admire.html`: people I admire, with portraits and links into the Lecture Library
- `assets/style.css`: all styling. Change the colours at the top (`:root`).
- `assets/fonts/`: Fraunces (headings) and Inter (text), both under the SIL Open Font License, served from the site itself
- `assets/sunrise-day.svg`: the hero illustration
- `assets/img/`: photos. `chandan.jpg` is the portrait in the hero (replace the file to change it, keep it square); the others are the people on the admire page, with credits on that page
- `assets/lectures.css`, `assets/lectures.js`: the Lecture Library
- `assets/lectures-data.json`, `assets/lectures-summary.json`: the library's index (generated, do not edit by hand)
- `assets/home.js`: fills the Lecture Library teaser on the home page
- `tools/`: scripts that rebuild the library index (see `tools/README.md`)

## How to expand

- **Add a course:** in `teaching.html`, copy an `<article class="card course">` block and edit it.
- **Add a paper:** in `publications.html`, follow the commented example.
- **Add a person:** in `admire.html`, copy an `<article class="card person">` block, put a square photo in `assets/img/`, and keep the credit line (public-domain or openly licensed images are on Wikimedia Commons).
- **Add contact links** (email, LinkedIn, Google Scholar): see the comment in the Contact section of `index.html`.
- **Add a new page:** copy `publications.html`, rename it, edit the content, then add a
  `<li><a href="newpage.html">Name</a></li>` line to the `<nav>` in every page.

## Refreshing the Lecture Library (monthly)

```bash
bash tools/fetch_channel.sh      # needs yt-dlp: pip install yt-dlp
git add -A && git commit -m "Refresh lecture index" && git push
```

Only videos added since the last run are fetched in full. Details, and how to fix a wrong tag, are in `tools/README.md`.
