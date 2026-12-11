# The Brickyard on Main — static site (GitHub Pages)

Preview: https://thesgtpepper.github.io/brickyardonmain/ (noindex, no CNAME — the live domain is untouched)

## Build
    pip install beautifulsoup4
    python3 build.py          # writes ./prod
    python3 verify.py <url> --shots   # needs playwright + chrome

GitHub Actions (`.github/workflows/pages.yml`) runs `build.py` and deploys `prod/` on every push to `main`.

## Going live (one line)
Set `LIVE_MODE = True` at the top of `build.py` and push. That:
- writes `CNAME` = `www.brickyardonmain.com`
- removes `<meta name="robots" content="noindex, nofollow">`
- writes an allow-all `robots.txt` + `sitemap.xml`, switches canonicals/OG URLs to the real domain
- turns on the existing GA4 tag (G-8FEVBR9G9G)
Then point DNS at GitHub Pages (separate step).

## Content sources
- All copy, rates, capacities, testimonials, FAQ, contact details and photos were captured from the live
  brickyardonmain.com on 2026-12-10 (`content/`, `assets/manifest.json` maps every image to its original URL).
- Photos are self-hosted in `assets/img` (WebP 800/1600 + JPG/PNG fallback).
- HoneyBook inquiry widget: the live placement (PID 5ce1fbaf278ecd58e6021c55), on Home + Contact.
- Light wording edits for inclusive language: "brides" → "couples" (FAQ), "man cave"/"for the guys" lines
  reworded (Inclusions/FAQ), "handicap accessible" → "accessible", one profanity in a couple's story asterisked.
- Every old URL still resolves: same slugs for all pages/posts, plus redirect stubs (see `REDIRECTS` in build.py).
