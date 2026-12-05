# CineForge project homepage

Public homepage: https://robertofalcongonzalez.github.io/

Interactive studio: https://cineforge-studio.robertofalcon-social.chatgpt.site/

Source: https://github.com/robertofalcongonzalez/cineforge-3d-studio

This static page provides the project introduction, privacy policy and a single
320 Ã— 50 AdSense slot (1992355356) for publisher ca-pub-4434840104092492. Google
approval is still required. Auto ads require a separate check in the AdSense
dashboard; that setting was not verified in this local revision. The editor uses a different
origin and has no advertising code.

Every page loads storage-cleanup.js. Only the homepage includes adsense.js,
after cleanup. Advertising is blocked
unless the old BYOK configuration was removed and the removal verified. Keep
this order. Local projects are preserved; the old studio URL provides downloads.
Do not add API-key entry fields or editor functionality to this origin.

Publish index.html, privacy.html, storage-cleanup.js, adsense.js, ads.txt and
.nojekyll together. The Google consent message points to /privacy.html.

## Homepage revision — 2026-12-04

The landing is now pt-BR, with authentic studio capture, textual tutorial, FAQ,
contact, terms, privacy and SEO assets. Advertising defaults to OFF
(`data-adsense-ready="false"`). Only / and /index.html can load the optional
loader. Privacy, contact and terms never load it. Existing publisher and slot
identifiers are preserved; this does not assert Google approval.

This directory is the complete homepage publication source. Advertising remains
disabled; a future authorized activation must verify Google approval and consent
behavior. The historical enabled state in other AdSense notes describes
an earlier revision and does not override this local flag.

Publish the complete directory, including landing.css, favicon.svg, robots.txt,
sitemap.xml, contact.html, terms.html, 404.html and assets/studio.png.
No editor bundles or API-key controls belong on this origin.

This repository contains the homepage, not the studio build. Basic preview:
`python -m http.server 5194 --bind 127.0.0.1` from this directory. That Python
server does not implement HTTP byte ranges, so video seeking must be checked
with a range-capable server. The browser test provides one automatically:
`python tests/verify_homepage.py` (requires Python Playwright and Microsoft Edge).

The practical guide at `#exemplos` uses a real local WebM export of “El mensaje”,
with native controls, a frame extracted from the clip as poster and no autoplay.
See [specification and plan](docs/homepage-guide.md) and
[verification and outstanding public checks](docs/homepage-verification.md).
