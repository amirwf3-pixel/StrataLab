# StrataLab static showcase

This directory is a standalone, content-only site made from HTML and CSS. It has no build step, runtime dependencies, scripts, forms, tracking, or browser calculations. Keep it separate from `src/stratalab/web/`, which is the functional Flask/Jinja application.

## Preview locally

From the repository root, serve the repository so the page is tested under a path prefix like a GitHub Pages project site:

```bash
python -m http.server 8000 --bind 0.0.0.0
```

Open <http://127.0.0.1:8000/static-showcase/>. To preview only this directory at the domain root, run `python -m http.server 8000 --directory static-showcase`; that is convenient but does not exercise the project-subpath case.

## Files

- `index.html` — all showcase content and internal section navigation.
- `styles.css` — responsive layout and focus styling.

The repository's `tests/static_showcase/test_site.py` checks content boundaries, semantic landmarks, same-page anchors, relative asset paths and the responsive/focus CSS contracts. These files do not configure GitHub Pages or authorize publication.
