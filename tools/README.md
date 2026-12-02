# Updating the site

The page is generated from `src/Main.dc.html` (design source; all show and release data lives in the
`renderVals()` block at the bottom of that file).

    python3 tools/render.py src/Main.dc.html index.html

Requires python3 and node. Commit both `src/Main.dc.html` and `index.html`.
