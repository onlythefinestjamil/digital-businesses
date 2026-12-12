# HANDOFF

For the next agent (Hermes). Owner: Jamil Mateen Johnson (Momentum Labs / Illustrators Ent LLC). Repo: public `digital-businesses`. Branch for this work: `fix/launch-2027`. Do not merge, deploy, change billing, or edit production environment.

## What this is

A coloring-book prototype for **Milo the Axolotl** (ages 4–6), plus two older drafts. It is not a mobile app and not a website. There is no login, no payment code, and no store project.

The current interior is `Coloring_Books/Milo_36_Page_Prototype/`: 37 SVG pages from `generate_v3.py` (36 plus a Born to Swim bonus) and `Milo_Coloring_Book_v3_FULL.pdf`. `generate_v2.py` is the previous 36-page draft. `Milo_Prototype/` is the first 36-page interior. `Coloring_Books/Milo_the_Axolotl/` is an archived early sprint with 5 drawings. See `ARCHIVED.md`. The files stay in the tree.

## Stack

- Node.js scripts in `Milo_Prototype/`. Standard library only (`fs`, `path`). No `package.json`.
- Python generators: `generate_v2.py`, `generate_v3.py`. Standard library only.
- PDF: `make_pdf.py` with `svglib==2.5.0` and `reportlab==5.1.3` (`requirements.txt`). Transitive pins and hashes are in `requirements.lock`.
- Pages are SVG at 2550×3300 (8.5×11 at 300 DPI).
- No TypeScript, ESLint, Expo, `app.json`, `eas.json`, Info.plist, or Android manifest.
- No CI existed. `.github/workflows/check.yml` now runs syntax checks, unit tests, and a PDF smoke build. It does not deploy. The actions are `checkout` v7, `setup-node` v7, and `setup-python` v7, which run on Node 24. The job itself still uses Node 22 and Python 3.12.

## How to run, build, and test

No environment variables. `.env.example` says so. `.gitignore` ignores `.env` and `.env.*`.

The Makefile is the entry point: `make build`, `make preflight`, `make proof`, `make test`. `make build-4pt` is the optional 4pt interior. `make interiors` builds the three trims with placeholder front matter (the 8.25×11 one is also single-sided). `make help` lists them. The older scripts still run on their own. Archived folders, `Milo_Prototype/`, `generate_v2.py`, and `generate_v3_plain.py` stay, because they are the earlier interiors. No other source file was unused.

```bash
make build
make preflight
make test
python3 Coloring_Books/Milo_36_Page_Prototype/generate_v2.py
node Milo_Prototype/build_prototype.js
```

`node Milo_Prototype/generate_prototype.js` writes all 36 pages. It loads `complete_pages.js` for pages 34–36. `build_prototype.js` runs that, then the contact sheet. `complete_pages.js` can still be run on its own.

The early review sheet is `Coloring_Books/Milo_the_Axolotl/review/index.html`. Image paths are `../source/`.

## Checks, before and after

Before this pass, on `main` (`055a2d7`):

| Check | Result |
| --- | --- |
| `node --check` on the 3 Node scripts | Pass |
| `python3 -m py_compile` on the 3 Python scripts | Pass |
| Unit tests, TypeScript, ESLint | None existed |
| `npm audit` | Fail, `ENOLOCK`. No `package.json`. Confirmed, not invented. |
| SVG parse | 118 files, 0 failures. An earlier audit said 114. That count was the 109 numbered pages plus 5 sprint sources, and it skipped the two contact sheets, the cover concept, and the character reference. |
| PDF | The committed file was a 37-page build. `make_pdf.py` still saved a PDF when a page was missing. |
| `pip-audit` | Not run before, because there was no requirements file. |
| Expo / prebuild | Not an Expo project. |

After this pass:

| Check | Result |
| --- | --- |
| `node --check` on 4 Node scripts (added `build_prototype.js`) | Pass |
| `python3 -m py_compile` on the 3 Python scripts | Pass |
| `python3 -m unittest discover -s tests -v` | 23 tests, pass. Includes margins, embedded fonts, 1pt inner marks, 4pt gill samples, trim geometry, the cover template, and color-by-number labels. |
| `make_pdf.py` | 37/37 pages, exit 0. Missing pages now exit 1 and do not write a PDF. |
| `pip-audit -r requirements.lock --disable-pip` | No known vulnerabilities. `requirements.lock` hash-pins the direct pins and the transitive tree (charset-normalizer, cssselect2, lxml, pillow, tinycss2, webencodings, plus reportlab and svglib). |
| `npm audit` | Still `ENOLOCK`, on purpose. There are no Node dependencies, so no lockfile was added. |
| Generator idempotence | A second run of v1, v2, and v3 produced no file changes. |

The first GitHub Actions run of `check` failed on `test_pdf_build_refuses_a_missing_page`. The runner has not installed the PDF packages during unit checks, so `build_pdf` returned 2 (import error) instead of 1 (missing page). Missing pages are now rejected before that import. The PDF smoke step installs `requirements.lock` with hashes, audits it, and builds the book. The workflow does not deploy.

## What this pass changed

- Generators write next to the script. They no longer use a hardcoded Windows path.
- v3 outline stroke is 2pt (`stroke-width="8.33"` at 300 DPI). It was 4 canvas units, about 1pt. v2 uses the same 2pt constant. See the stroke note under P0.
- v3 page numbers sit inside the 0.5in margin (`y="3130"`). They were 0.2in from the trim. v2 page numbers match.
- v3 page 8 counts five numbered bubbles. The extra unnumbered cluster is gone.
- v3 page 11 trace path is dashed.
- v3 page 13 dashed guides join circle–circle, star–star, and square–square.
- v3 page 16 flower stems stop above the instruction. They used to reach y=3250.
- v3 page 29 is a maze that blocks a straight line from the entrance to the exit. v2 page 29 matches that fix. v2 previously had the same non-blocking walls; its match page never drew the wrong guide lines.
- v3 floor art that sat on the instruction or in the trim was lifted. A unit test rejects geometry below y=3150.
- v3 draw boxes (pages 22 and 36) stop above the instruction, and the inner box on page 22 is dashed.
- `make_pdf.py` fails closed. A missing page is rejected before the PDF libraries are imported, so the unit test runs on a runner that has not installed `requirements.txt`. Those packages are installed only for the PDF smoke step. `requirements.txt` pins them.
- Review sheet image paths point at `../source/`. The page has `lang`, a description, and alt text.
- v1 page 22 has 10 leaves, matching the answer key, and the digit row is not stroked by the outline group.
- v1 page 18 choices are labeled listen, share, and push.
- v1 "DRAW HERE" text is no longer stroked.
- `build_prototype.js` builds all 36 v1 pages and a contact sheet that embeds the art. The old sheet was 36 boxes that said "SVG PAGE".
- v2 contact sheet uses nested SVG viewports instead of wrapping a full document in a scaled group.
- Removed the dead `moon(...) if False` call in `generate_v3.py`. `moon` was not defined.
- Added `tests/test_launch_checks.py`, `.github/workflows/check.yml`, root `README.md`, `.gitignore`, `.env.example`, and `Milo_v3_Activity_Answer_Key.md`.
- Manifest now says 4 rows are drawn and 32 are pending, and points at v3.

### Margin pass

- v2 seaweed roots, the v2 trace, and the v2 draw boxes no longer sit on the 0.5in line. v3 waves, edge seaweed, edge starfish, the trace, and the draw boxes were inset the same way. v1 pages 5, 13, 16, and 29 were the only v1 pages whose ink crossed the margin; those four drawings moved inward.
- `tests/svg_bounds.py` measures stroked ink (not text) and `test_art_stays_inside_the_half_inch_margin_on_every_page` covers all 109 numbered pages (36 v1, 36 v2, 37 v3).
- The v3 PDF was rebuilt from the inset pages (still 37 pages, letter size, no bleed).

### Print groundwork

- `make_pdf.py --trim 8.5x11 --bleed 0.125 --gutter 0.375 --marks` writes a proof. Omit every flag and the output is still `Milo_Coloring_Book_v3_FULL.pdf` at letter size. The example numbers are not a printer spec.
- The proof puts the existing SVG on the trim. Bleed is blank. Marks sit outside the bleed in a 0.25in slug. Gutter is removed from the content width and kept on the spine side (left on odd pages, right on even pages).
- `preflight.py` checks 37 pages, 2550×3300 SVG pages, ink inside 0.5in, strokes (error above 2.5pt or below 0.25pt; warning under 1.25pt), PDF page count, media box, and font embedding. A named font that is not embedded is an error. The letter PDF embeds Liberation Sans regular and bold (OFL, `fonts/liberation/`). Strokes are 2pt outlines, 1.5pt guides, and 1pt inner marks. Anything under 1pt fails preflight. The old inner mark was 0.72pt.

### Decision drafts

`docs/` holds four drafts and an index. They do not choose a channel, a license, a trim, a title, an imprint, or a price, and they do not add a `LICENSE` file.

## Launch blockers

### P0 — must fix before a 2027 launch

1. **No app to submit, if the target is the stores.** Verified: no bundle id, package name, version, build numbers, icons, splash, permission strings, EAS, privacy policy, `app.json`, or native project. Ages 4–6 means a kids app also needs a COPPA/Kids privacy policy before any account or data collection. There is no login, so Sign in with Apple and account deletion are not required yet. This stays open because building an app is a product decision. See Needs Jamil's OK.
2. **A real 4–6pt preschool stroke needs new art.** Verified the bug: v2's comment said 4pt and the code used 4 canvas units (~0.96pt). On a 390px-wide phone that is about 0.6px and disappears. A render at 4pt (`stroke-width` ~16.7) fused the gill fronds into shapes a child cannot color. This pass sets 2pt, the heaviest weight that kept the fronds separate. 2pt is still thin on a phone at full-page fit (~1.2px). Do not bump the constant to 4pt without redrawing the characters.
3. **Not print-ready.** Trim, bleed, and gutter are now parameters on `make_pdf.py`. The default is still the letter PDF: 8.5×11, bleed 0, gutter 0, no marks. `--bleed`, `--gutter`, and `--marks` write a proof that does not extend art into the bleed. `preflight.py` fails if a font is not embedded. The letter PDF embeds Liberation Sans. There is still no chosen printer spec, no paper test, and no human page-by-page visual QA.
4. **No LICENSE.** The repo is public. Do not add a license without the owner.
5. **Which interior ships is unconfirmed.** This pass treats v3 as current. v1, v2, and the early sprint are still in the tree and disagree with each other.

### P1 — should fix

1. Early sprint: archived, not deleted. 32 of 36 manifest rows were never drawn. `Coloring_Books/Milo_the_Axolotl/ARCHIVED.md` says the working interior is v3 and that shipping v3 is still Jamil's decision. The review sheet still shows the 5 files that exist.
2. v2 seaweed and similar floor drawings used to root on the margin. Fixed. v1, v2, and v3 page art now stays inside the 0.5in safe box, including the stroke. `tests/svg_bounds.py` enforces that on every numbered page. Text (titles, instructions, page numbers) is not part of that ink check. Contact sheets are previews, not pages. The early sprint sketches are not letter-size interiors and are not in that test.
3. Page lines are short and use the same sentence shapes (Color, Count, Trace, Match, Draw, Find, Connect). A grown-up note draft is `drafts/caregiver_note.svg` and `docs/caregiver-note-draft.md`. It is not in the 37-page PDF. A person still needs to read the lines aloud with a child.
4. Shores and plants were added again on pages that were still mostly empty (Bloop, starfish, big-and-small, shapes, notes, count-to-ten). Regions stay large. `generate_v3_plain.py` still writes the earlier art to `pages_v3_plain/` (gitignored). A human illustrator pass is still open. Inner marks are 1pt.
5. Dependency audit now covers the hashed lock, not only the two direct pins. `pip-audit 2.10.1` reported no known vulnerabilities. CI installs with `--require-hashes`.
6. Local HTML is the two review sheets (archived sprint, and v3). Both have a title, description, language, alt text, and a main landmark. There is no public marketing site to do SEO for.
7. Print-page accessibility (instruction size, contrast) needs a person. Review PNGs and a checklist are in `docs/human-review-checklist.md`. `render_proof.py` writes gitignored PNGs. CI uploads them as the `milo-page-review` artifact. That artifact is not a release.

### P2 — nice to have

1. v1 contact sheet used to be placeholders. It now embeds the pages.
2. v2 contact sheet still holds all 36 pages, which is what a contact sheet is for. The wrap is now a nested viewport.
3. Running `generate_prototype.js` alone used to stop at page 33. It now loads `complete_pages.js` and writes all 36. The contact sheet is still `build_prototype.js`.
4. Dead moon branch removed.
5. Color-by-number digits on v2 and v3 page 26 sit inside their shapes. A test checks each `data-label` anchor. The legend (1 blue, 2 green, 3 yellow) stays beside the key, not inside a shape.

## Audit checklist

Every item from the attached audit, checked against the repo rather than trusted.

| Audit item | Verdict | Status |
| --- | --- | --- |
| Not an app. No bundle id, version, icons, splash, EAS, privacy policy. Kids/COPPA if it is a store app. | True. No app shell. | Open. Needs Jamil's OK. |
| Stroke is 4 canvas units (~1pt), not 4pt. `generate_v3.py` and `generate_v2.py`. | True. 4/300×72 = 0.96pt. | Partial. Now 2pt in real points. 4pt fuses gills. P0 redraw. |
| v3 match lines join circle to star and rect to circle. | True before the fix. | Fixed. Guides are dashed and join like shapes. |
| v3 "dotted" trace is solid. No `dasharray` in v3. | True before the fix. v2 already had a dash, at a hairline width. | Fixed in v3. v2 dash widened to the 2pt outline. |
| v3 maze does not block the path. | True. Same bug in v2. | Fixed in v3 and v2. |
| v3 count page adds 6 extra bubbles. | True. `bubbles(..., 6, ...)` after five numbered bubbles. | Fixed. Page 8 has five bubbles. |
| v3 flower stems cross the footer (y=3250). | True. | Fixed. Stems end at y=2350. Other floor art that crossed the instruction was lifted. |
| Generators write only a hardcoded Windows path. | True, both generators. | Fixed. Output is beside the script. |
| Review images 404, 5/5. | True. `index.html` looked in its own folder. Files are in `../source/`. | Fixed. |
| Manifest: 31 pages still pending. | Wrong count. 4 rows are Done, 32 are Pending. The fifth SVG is the turnaround, not a page row. | The folder is archived and the 32 pages stay undrawn. Nothing was deleted. |
| Answer key says 10 leaves; art has 9. Digits inherit stroke-width 9. | True. Nine `l` commands. The digit `<text>` sat inside the stroked group. | Fixed. 10 leaves, `stroke="none"` on the digits. |
| v1 page 18 choices are unlabeled icons. | True. | Fixed. Labels: listen, share, push. |
| `make_pdf.py` still saves if a page is missing. No dependency file. | True. | Fixed. Fail closed. `requirements.txt` added. |
| Page numbers 0.2in from the trim (`H-60`). | True for v3 and v2. 60/300 = 0.2in. | Fixed. Baseline is `H - MARGIN - 20` (0.57in). |
| No tests or CI. | True. | Fixed. `tests/` and `.github/workflows/check.yml`. |
| v2 contact sheet nests 36 SVGs. | True. A full `<svg>` document was placed inside a scaled `<g>`. | Fixed as a nested viewport. The sheet still contains 36 pages. |
| `generate_prototype.js` writes 33 pages; 34–36 need `complete_pages.js`. | True before the fix. | Fixed. `generate_prototype.js` loads `complete_pages.js`. `build_prototype.js` then builds the contact sheet. |
| Dead `moon` branch in `generate_v3.py`. | True. `moon(...) if False`. `moon` was never defined. | Removed. |
| iOS/Android not ready. No login, so Sign in with Apple is N/A. | True. | Open with the app-vs-print decision. |
| No committed secrets. PDF rebuild 37/37. `pip-audit` clean. | No secret-like strings found (keys, tokens, private keys). PDF rebuild reproduced at 37/37. The hashed lock audited clean. | Holds. See rotation. |

## Decision sheet

Nothing in this table is chosen. Each row is a question, the options, and where the sample lives.

| Decision | Options | Sample |
| --- | --- | --- |
| Stroke | Keep 2pt (the book today), or use a redraw so 4pt stays colorable | `drafts/stroke_compare.svg`. The review artifact adds `stroke_compare.png`. |
| Trim | 8.5×11 no bleed (the default PDF). 8×10 with outside bleed (KDP paperback). 8.25×11 with outside bleed (KDP hardcover list, not paperback). | `docs/trim-size-options.md`. CI builds the two bleed files under `/tmp` and preflights them. |
| Paper, for the spine only | White 0.002252 in/page, cream 0.0025, groundwood 0.00235, color 0.002347. KDP's published multipliers. | `drafts/cover_template.svg` lists all four. The picture uses color paper as labeled example geometry. |
| Title, imprint, price | Still blank | The cover template prints `[TITLE]`, `[IMPRINT]`, and `[PRICE]` only. |
| Channel | Print, kids app, or both | `docs/print-vs-app.md` |
| License and public repo | Code license and art license can differ. The repo can stay public or not. | `docs/license-options.md`. No `LICENSE` file. |
| Which interior ships | v3 is the working interior, including the bonus page. v1, v2, and the archived sprint stay in the tree. | Not selected. |
| AI disclosure at listing | The metadata draft says the SVGs are procedural. Confirm before any listing. | `Milo_Prototype/Milo_Metadata_Draft.md` |

## Needs Jamil's OK

1. **Launch channel.** Print (KDP or another printer) or a kids app (App Store / Play Store) or both. Options are in `docs/print-vs-app.md`. This pass did not add an app, a privacy policy, or a terms page. A kids app or any site that collects data needs a COPPA privacy policy first (`docs/coppa-kids-privacy-checklist.md`). A print book does not, until there is a site.
2. **Stroke.** Accept 2pt for this geometry, or use the optional 4pt interior. `generate_v3.py --outline 4` writes all 37 pages to `pages_4pt/` (gitignored) with gill lobes spaced so the 4pt stroke leaves paper between them. The default PDF stays 2pt. The four-page side-by-side sheet is still `drafts/stroke_compare.svg`. The review artifact includes `proof/4pt/`. Preflight fails a colorable opening under 0.20 inch (a long region, a concentric band, or a channel between long lines) and an outline that comes back within 0.04 inch of its start without closing. Marks shorter than 0.50 inch, including pupils, are not regions.
3. **Canonical interior.** Confirm v3, including the page 37 bonus, is the book. v1 and v2 stay as history unless you want them removed.
4. **Names, title, imprint.** Metadata in `Milo_Metadata_Draft.md` is a private draft. "Little Lantern Press" appears only as a pending manifest row. Pricing is intentionally unset. A cover spread with `[TITLE]`, `[IMPRINT]`, and `[PRICE]` is `drafts/cover_template.svg`. Spine width is computed from KDP's published per-page multipliers for white, cream, groundwood, and color paper. None of those is selected.
5. **Printer spec.** Trim, bleed, gutter, paper, ISBN. Not chosen here. Blank questions are in `docs/printer-spec-questionnaire.md`. Three optional builds, and which public lists they match, are in `docs/trim-size-options.md`. `--front-matter` adds placeholder title, copyright (`[IMPRINT]`, `[YEAR]`), and how-to pages. `--single-sided` adds a blank back after each coloring page. The default PDF is still the 37 coloring pages.
6. **License and whether this public repo stays public** once the art is commercial. No `LICENSE` file was added. Options, with art and code separated, are in `docs/license-options.md`.
7. **Publication, accounts, listings, uploads.** The existing QA notes say those are not authorized. This pass did not do them.
8. **AI / platform disclosure** at listing time. The metadata draft says the SVGs are procedural, not from a generative image tool. Confirm before any listing.

## Secrets and rotation

No secrets, API keys, tokens, or private keys were found in the tree. Nothing to rotate. No value was copied into `.env` or `.env.example`.

The generators did contain a hardcoded local Windows output path (a filesystem path, not a credential). That path was removed from the working tree. It remains in git history on `main`. Do not treat it as a secret, and do not rewrite history to scrub it unless the owner asks.

## Next steps

1. Get the decisions above. Drafts that do not choose for you are in `docs/`. Do not start an app shell or a privacy policy until the channel is chosen.
2. If the channel is print: Jamil picks trim, bleed, gutter, paper, 2pt or 4pt, and single-sided or not. `make interiors` and `make build-4pt` build every option. `make proof` writes the page PNGs. Then a human pass over all 37 v3 pages and a test print. The PDF embeds Liberation Sans.
3. If the channel is a kids app: the owner writes the COPPA policy and the product scope first. A store project would be new work, not a silent edit of these generators.
4. Keep shipping on `fix/launch-2027`. Fetch and rebase onto the remote branch before every push. If a draft PR for this branch already exists, push to it. Do not open a second PR. Do not merge.
