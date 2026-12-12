# Print, app, or both

Draft comparison. This file does not pick a channel, a price, a title, or a store.

What exists today is a coloring-book interior: SVG pages, two older drafts, one archived sprint, and a letter-size PDF. There is no app project and no website.

## What each channel still needs

| | Print | Kids app | Both |
| --- | --- | --- | --- |
| Already in the repo | 37-page v3 interior, 2pt outlines, 0.5in safe margin, a letter PDF, an optional bleed/gutter/marks proof, preflight | The same drawings could be screens later | The same drawings |
| Not in the repo | Chosen trim, bleed, gutter, paper, binding, ISBN, imprint, title, cover, barcode, embedded fonts, a paper test, a human page-by-page pass | Bundle id, version, icons, splash, store listing, kids-category setup, a parent privacy policy if anything is collected | Both columns |
| Privacy | No COPPA notice until there is a site or any data collection | Ages 4–6. A kids listing is stricter than a generic app even if the app collects nothing. See `coppa-kids-privacy-checklist.md` | The app/site rules apply to the app/site. The book does not inherit them |
| Accounts | None | None today. Sign in with Apple and account deletion show up only if accounts are added | Same |
| This repo should not grow | A listing, an upload, or a price | An app shell, an SDK, or a store build, until the channel is chosen | Either of those |

## Facts that stay true either way

- v3 is the working interior. v1, v2, and the archived sprint disagree with it. Confirming v3 as the shipped book is a separate decision.
- Outlines are 2pt. A 4–6pt stroke needs a redraw. That choice is independent of print versus app, and 2pt is thin on a phone at full-page fit.
- The PDF names Helvetica and Helvetica-Bold and does not embed them. A print shop may want an embedded font. An app would draw the SVG strokes and would not use that PDF.
- Nothing here is cleared to publish, list, price, or upload.

## Pick one

- [ ] Print only
- [ ] Kids app only
- [ ] Both, and which one is first
- [ ] Neither yet
