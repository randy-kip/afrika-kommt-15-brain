# Deck versions

The live deck is always `/deck/`, now hosted at https://cohort15-presentation.pages.dev/deck/ (Cloudflare Pages; the GitHub Pages copy also stays online). Each version that was shown to someone, or that came before a big change, is frozen and stays online:

| Version | Open it | Git tag | What it was |
|---|---|---|---|
| 27 Nov, GIZ dry run | [/deck-versions/2026-11-27-giz-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-27-giz-dry-run/) | `deck-2026-11-27-giz-dry-run` | As shown at the 14:00 GIZ virtual dry run |
| 29 Nov, before feedback round | [/deck-versions/2026-11-29-before-giz-feedback/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-before-giz-feedback/) | `deck-2026-11-29-before-giz-feedback` | After the 27 Nov fixes, before the 29 Nov doc and GIZ feedback |
| 29 Nov, sent to GIZ | [/deck-versions/2026-11-29-sent-to-giz/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-sent-to-giz/) | `deck-2026-11-29-sent-to-giz` | Phase 1 of the feedback round: new fellow cards, profile updates, What We Offer, sound and performance |
| 29 Nov, for the physical dry run | [/deck-versions/2026-11-29-physical-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-physical-dry-run/) | `deck-2026-11-29-physical-dry-run` | Phase 2: doc v2 fixes, Business Culture, What We Expect, Outro with QR code, end credits |
| 29 Nov evening, final for the dry run | [/deck-versions/2026-11-29-final-for-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-final-for-dry-run/) | `deck-2026-11-29-final-for-dry-run` | Adds the presenter view (P), fact-checked game, baobab mark, official AK logo, blooper reel |
| 30 Nov, v3 feedback | [/deck-versions/2026-11-30-v3-feedback/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-30-v3-feedback/) | `deck-2026-11-30-v3-feedback` | Fewer clicks, What We Expect in five slides, fellow and tile updates, QR code last, 40-minute plan in the presenter view |
| 1 Dec, card grids (before carousels) | [/deck-versions/2026-12-01-card-grid/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-01-card-grid/) | `deck-2026-12-01-card-grid` | Last version with fellow card grids: official names only, bigger photos, bigger company names on Six things, carousel test removed |
| 1 Dec, carousels | [/deck-versions/2026-12-01-carousels/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-01-carousels/) | `deck-2026-12-01-carousels` | Each country's fellows as one carousel: one person at a time, 4 seconds each, a click skips ahead. To go back to card grids, set FELLOW_CAROUSEL to false in app/deck.html |
| 1 Dec, before v4 feedback | [/deck-versions/2026-12-01-before-v4/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-01-before-v4/) | `deck-2026-12-01-before-v4` | Carousels plus the blooper reel fix (plays from memory), before the v4 doc feedback |
| 1 Dec, v4 feedback | [/deck-versions/2026-12-01-v4-feedback/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-01-v4-feedback/) | `deck-2026-12-01-v4-feedback` | Guessing game for 5 countries (Cameroon, Egypt, Ethiopia, Ghana, Morocco), one-fact intros for the other 6, self-introductions in the notes, Meaza and Salma updates, slides 39/40 without duplicates and with bigger cards, credits end on one screen with the QR code |
| 2 Dec, game first | [/deck-versions/2026-12-02-game-first/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-02-game-first/) | `deck-2026-12-02-game-first` | Game countries first, by region (Egypt, Morocco, Ethiopia, Ghana, Cameroon), a bridge slide, then Malawi, Sudan, Tanzania, Uganda, Kenya, Nigeria; carousels 11 s per fellow |
| 2 Dec, What We Expect order | [/deck-versions/2026-12-02-expect-order/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-02-expect-order/) | `deck-2026-12-02-expect-order` | “A story planted a seed” now before “Our expectations become three ambitions”; slide 45 lists three items: Knowledge and Cultural exchange, Problem solving approach, Experience and perspective |
| 3 Dec, before v5 feedback | [/deck-versions/2026-12-03-before-v5/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-03-before-v5/) | `deck-2026-12-03-before-v5` | As on 2 Dec, before the v5 doc feedback |
| 3 Dec, v5 direct changes | [/deck-versions/2026-12-03-v5-direct/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-03-v5-direct/) | `deck-2026-12-03-v5-direct` | v5 items 1-8: old slides 3 and 35 removed (54 slides), “Do you know the continent?” cue, a fun and a business fact for every country, bigger colour-coded company names, Deutschland in flag colours, bulleted and spaced “Bring us into the rooms” |
| 3 Dec, before v6 feedback | [/deck-versions/2026-12-03-before-v6/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-03-before-v6/) | `deck-2026-12-03-before-v6` | v5 direct changes plus the review options, before the v6 doc feedback |
| 3 Dec, v6 feedback | [/deck-versions/2026-12-03-v6/](https://cohort15-presentation.pages.dev/deck-versions/2026-12-03-v6/) | `deck-2026-12-03-v6` | Six things as six branches of the baobab (company figures under each, the fruit falls straight onto the clinic, then into “Thirty-two of us”), videography credits, Morocco: goats + phosphate, Ethiopia: 13 months and 2019 combined, Germany and Africa maps level. Deutschland label alternatives at ?options=deutschland |

## How versions are kept

- Every change is a git commit on `main`; `git log -- app/deck.html` is the full history.
- Before a big change, or after a version is shown or sent: `node scripts/freeze-deck.mjs <yyyy-mm-dd-label> "<what it was>"`, then commit and `git tag deck-<yyyy-mm-dd-label>` and push with `--tags`.
- Frozen folders are never edited. To go back to an old version, open its folder, or check out its tag.
- Every tag also has a GitHub Release with a zip of that deck, which runs offline from a laptop.

## Hosting and exports

- Live deck: https://cohort15-presentation.pages.dev/deck/ (Cloudflare Pages). After any change: `node scripts/build-deck.mjs`, then `npx wrangler pages deploy release --project-name cohort15-presentation --branch main`, then commit and push. The GitHub Pages copy updates on push.
- Offline HTML: `node scripts/export-html.mjs` makes `exports/html/ak15-deck/` and `exports/ak15-deck-html-<date>.zip`. Unzip and double-click `index.html`; no server or internet needed (offline it uses the system font).
- PowerPoint with motion: with the local server running (`node scripts/serve.mjs release 8015`), `node scripts/export-motion.mjs` records every click as a short video (about 15 minutes), then `python scripts/build-pptx.py` makes `exports/ak15-deck-motion-<date>.pptx`. One PowerPoint slide per click; each plays its motion automatically, carousels move on after 11 seconds, the blooper reel plays in its frame, and the speaker notes are included. Sound effects are not included.
- `exports/` is not in git (large files); each export is attached to a GitHub Release instead.
