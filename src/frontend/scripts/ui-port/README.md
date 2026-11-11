# UI port tools

Helpers that turn a design board (`docs/analysis-and-design/ui-design/boards/<Name>.dc.html`) into starting material for a React page. They only read the boards; nothing here runs in the app.

```bash
cd src/frontend/scripts/ui-port
export BOARDS=../../../../docs/analysis-and-design/ui-design/boards/   # trailing slash
export OUT=/tmp/ui-port                                                 # any scratch folder
python3 split.py          # splits each board's CSS into shared rules and per-page rules
python3 mkcss.py          # writes $OUT/board.css and $OUT/pages/<Board>.css (scoped, in @layer components)
python3 strip.py Auth     # prints a board's markup with SVG and fox collapsed, to read the structure
python3 jsx.py Auth.dc.html $OUT/Auth.jsx   # board markup as JSX, a first draft to edit by hand
```

`src/styles/board.css` and the per-page `*.css` next to each page were produced this way. Do not regenerate them over the repo files: those now carry hand edits. Use `$OUT/pages/<Board>.css` as the start for a page that is not built yet. See `docs/analysis-and-design/ui-design/README.md`.

`css.py <out.css>` is the one-off that produced `landing.css` from the Main and Demo boards.
