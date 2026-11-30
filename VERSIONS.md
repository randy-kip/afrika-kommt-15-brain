# Deck versions

The live deck is always `/deck/`. Each version that was shown to someone, or that came before a big change, is frozen and stays online:

| Version | Open it | Git tag | What it was |
|---|---|---|---|
| 27 Nov, GIZ dry run | [/deck-versions/2026-11-27-giz-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-27-giz-dry-run/) | `deck-2026-11-27-giz-dry-run` | As shown at the 14:00 GIZ virtual dry run |
| 29 Nov, before feedback round | [/deck-versions/2026-11-29-before-giz-feedback/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-before-giz-feedback/) | `deck-2026-11-29-before-giz-feedback` | After the 27 Nov fixes, before the 29 Nov doc and GIZ feedback |
| 29 Nov, sent to GIZ | [/deck-versions/2026-11-29-sent-to-giz/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-sent-to-giz/) | `deck-2026-11-29-sent-to-giz` | Phase 1 of the feedback round: new fellow cards, profile updates, What We Offer, sound and performance |
| 29 Nov, for the physical dry run | [/deck-versions/2026-11-29-physical-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-physical-dry-run/) | `deck-2026-11-29-physical-dry-run` | Phase 2: doc v2 fixes, Business Culture, What We Expect, Outro with QR code, end credits |
| 29 Nov evening, final for the dry run | [/deck-versions/2026-11-29-final-for-dry-run/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-29-final-for-dry-run/) | `deck-2026-11-29-final-for-dry-run` | Adds the presenter view (P), fact-checked game, baobab mark, official AK logo, blooper reel |
| 30 Nov, v3 feedback | [/deck-versions/2026-11-30-v3-feedback/](https://randy-kip.github.io/afrika-kommt-15-brain/deck-versions/2026-11-30-v3-feedback/) | `deck-2026-11-30-v3-feedback` | Fewer clicks, What We Expect in five slides, fellow and tile updates, QR code last, 40-minute plan in the presenter view |

## How versions are kept

- Every change is a git commit on `main`; `git log -- app/deck.html` is the full history.
- Before a big change, or after a version is shown or sent: `node scripts/freeze-deck.mjs <yyyy-mm-dd-label> "<what it was>"`, then commit and `git tag deck-<yyyy-mm-dd-label>` and push with `--tags`.
- Frozen folders are never edited. To go back to an old version, open its folder, or check out its tag.
- Every tag also has a GitHub Release with a zip of that deck, which runs offline from a laptop.
