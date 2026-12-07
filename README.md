# chandan-iisc.github.io

Personal website of Chandan, PhD scholar, Electrical Engineering, IISc.

Plain HTML and CSS, with no build step. GitHub Pages serves the files as they are.

## Structure

- `index.html`: Home (intro, teaching highlights, contact)
- `teaching.html`: all TA-ships
- `publications.html`: papers (empty for now)
- `admire.html`: people I admire
- `assets/style.css`: all styling. Change the colours at the top (`:root`).

## How to expand

- **Add a course:** in `teaching.html`, copy a `<div class="entry">` block and edit it.
- **Add a paper:** in `publications.html`, follow the commented example.
- **Add a person:** in `admire.html`, copy a `<div class="person">` block.
- **Add a new page** (e.g. `blog.html`, `research.html`): copy `publications.html`, rename it,
  edit the content, then add a `<li><a href="blog.html">Blog</a></li>` line to the `<nav>` in every page.
- Search for `EDIT` in the files to find the places that still need your own details.
