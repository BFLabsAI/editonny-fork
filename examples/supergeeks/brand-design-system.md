# Brand design system (extracted from CSS)

Source: https://supergeeks.com.br/ · read 2026-11-18 · 5 stylesheets in `01-generated-assets/design/styles/` (Next.js build). Values only; no logos, images, product names or copy copied here.

## Type
- Families: **Nunito** (body; Google Fonts, free) ×11 · **Montserrat** (headings/display; Google Fonts, free) ×2 + imported 100–900 · Cyber (banner display, custom file) ×1 · Katakana (decorative matrix rain) ×1.
- Weights used: 300 (×24), 400 (×23), **800 (×14, h1)**, 600 (×8), 500 (×8), 700 (×6), 900 (×4).
- h1: weight 800, 3.62rem / line-height 4rem (desktop); a `span` inside h1 takes `--primary-color` (the brand word in red).
- Letter-spacing: 2px (×1), 1px (×1) — headings are not tracked.
- Wordmark (logo) is a custom rounded geometric face — not a web font; use the logo files, never retype it.

## Colour
- `--primary-color` **#ED2124** (brand red; ×26 + variable) · pressed/dark `--primary-color-800` #E21216 · tints #F04548, #F36466, #F47172, #F69092, #FEE9EA.
- `--secondary-color` **#428CE8** (blue; Franquias card, divider band) · tints #7BAFEF … #EDF4FD.
- `--text-primary` **#1B212F** (dark navy text) · black #000 (×19) · grey #888/#9E9E9E/#B5B5B5.
- Backgrounds: #FFFFFF (×90), #F0F0F0 (×13), #F6F8FC (×8).
- `--success-color` #3ED498 · checkmark green #2BC016 · `--warning-color` #FCC600.
- Glitch triad (banner "Matrículas abertas" RGB-split): **#00FFFC** (×15), **#FC00FF** (×15), **#FFFC00** (×15).

## Shape
- Radii: **1rem (×14)**, 50% (×11, circles/round buttons), .5rem (×5), 30–35px (pill buttons).
- Shadows: `0 12px 15px 0 rgba(0,0,0,.25)` (cards), `0 0 3px rgba(0,0,0,.16)`, `0 -5px 30px rgba(78,82,99,.3)`; green pulse ring `0 0 0 50px rgba(43,192,22,0)`.

## Motion
- Timing functions: **ease-in-out (×190)**, linear (×25, loops), ease-out (×13), ease (×2). The brand's feel is the smooth symmetric ease-in-out.
- Durations: **.2s (×132)** for UI, .3s / .6s (×12 each), .5s, .4s, 725ms/375ms; ambient loops 2–9s.

## Not found
- Caption style, video pacing, music/SFX taste: not in CSS → ASK ME (see MOTION.md open questions).
