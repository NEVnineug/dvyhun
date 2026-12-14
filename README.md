# Автошкола «Двигун» — сайт

A static site built from the sources in `src/`.

```bash
python3 src/build.py
```

The build generates all pages (`*/index.html`), `assets/css/styles.css`, `assets/js/main.js`, `sitemap.xml`, `robots.txt` and `404.html` in the repository root.

- `src/data.py`: facts (prices, cars, team, addresses, FAQ).
- `src/pages.py`, `src/lib.py`: page templates and components.
- `src/styles.css`, `src/main.js`: the design system and scripts.
- `src/content/`: blog posts and reviews (JSON).

Lead forms post to the existing Contact Form 7 form (ID 1510) on dvyhun.pp.ua.
