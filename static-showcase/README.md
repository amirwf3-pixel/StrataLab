# StrataLab static showcase

This directory contains a standalone, presentation-only site built with HTML and CSS.
It has no build step, runtime dependencies, scripts, forms, tracking, or browser
calculations. Keep it separate from `src/stratalab/web/`, which is the functional
Flask/Jinja application.

**Published showcase:** <https://amirwf3-pixel.github.io/StrataLab/>

The public page is a portfolio/demo surface only. It does not execute laboratory
calculations or accept real test observations.

## Deployment

The repository workflow at `.github/workflows/pages.yml` publishes this directory
to GitHub Pages when files under `static-showcase/` or the Pages workflow change on
`main`. The current deployment is configured as a project site under
`/StrataLab/`.

## Preview locally

From the repository root, serve the repository so the page is tested under the same
path prefix as GitHub Pages:

```bash
python -m http.server 8000 --bind 0.0.0.0
```

Open <http://127.0.0.1:8000/static-showcase/>. To preview only this directory at
the domain root, run
`python -m http.server 8000 --directory static-showcase`; that is convenient but
does not exercise the project-subpath case.

## Files

- `index.html` — showcase content and internal section navigation.
- `styles.css` — responsive layout and focus styling.

The repository's `tests/static_showcase/test_site.py` checks content boundaries,
semantic landmarks, same-page anchors, relative asset paths, and responsive/focus
CSS contracts.
