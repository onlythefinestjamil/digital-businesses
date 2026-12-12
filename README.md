# Digital Businesses

Private coloring-book prototype for **Milo the Axolotl**, owned by Jamil Mateen Johnson (Momentum Labs / Illustrators Ent LLC).

This repository is not a mobile app. There is no App Store or Play Store project, no website, and no account system. The current interior is the v3 generator: 37 SVG pages (36 plus a Born to Swim bonus) and a letter-size PDF.

## Layout

| Path | What it is |
| --- | --- |
| `Coloring_Books/Milo_36_Page_Prototype/` | Current book. `generate_v3.py` writes `pages_v3/`. `generate_v2.py` is the previous 36-page draft. |
| `Coloring_Books/Milo_the_Axolotl/` | Archived early sprint. Five drawings kept on disk. 32 manifest rows were never drawn. See `ARCHIVED.md`. |
| `Milo_Prototype/` | First 36-page interior, activity key, and QA notes. |

## Requirements

- Node.js 22 or newer. The scripts use only the standard library.
- Python 3.12 or newer for the generators, tests, and PDF build.
- PDF build only: `pip install --require-hashes -r requirements.lock`. Direct pins are in `requirements.txt` (`svglib==2.5.0`, `reportlab==5.1.3`). The lock also pins the transitive packages.

No environment variables. See `.env.example`. Do not commit a `.env` file.

## Run

`make` is the entry point. `make help` lists the targets.

```bash
make build       # 2pt pages and the letter PDF
make preflight   # SVG and PDF checks, including region size and closed outlines
make proof       # page PNGs under Coloring_Books/Milo_36_Page_Prototype/proof/
make test        # unit tests
```

`make build-4pt` writes the optional 4pt interior and `/tmp/milo-4pt.pdf`. `make interiors` builds the letter, 8×10, and 8.25×11 interiors with placeholder front matter. The 8.25×11 build is also single-sided (a blank back after each coloring page). None of those replace the letter PDF.

The same scripts still run on their own. Regenerate the current interior:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/generate_v3.py
```

Regenerate the older drafts:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/generate_v2.py
node Milo_Prototype/build_prototype.js
```

Open `Coloring_Books/Milo_36_Page_Prototype/review/index.html` for all 37 v3 pages. The grown-up note draft is `docs/caregiver-note-draft.md`. `generate_v3_plain.py` writes the earlier scenery to `pages_v3_plain/` and does not replace `pages_v3/`.

Open `Coloring_Books/Milo_the_Axolotl/review/index.html` in a browser for the five early drawings. The images are in `../source/`.

## Build the PDF

```bash
pip install --require-hashes -r requirements.lock
python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py
```

The script writes `Coloring_Books/Milo_36_Page_Prototype/Milo_Coloring_Book_v3_FULL.pdf`. It exits with an error and does not write the PDF if any of the 37 pages is missing or fails to parse.

That default is US Letter with no bleed and no gutter. A layout proof is separate and is not the file above:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py --bleed 0.125 --gutter 0.375 --marks --output /tmp/milo-proof.pdf
python3 Coloring_Books/Milo_36_Page_Prototype/preflight.py
```

The proof leaves the artwork on the trim. It does not paint into the bleed. Trim, bleed, and gutter are still an owner choice. See `HANDOFF.md`.

Page pictures for a human pass are not committed:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/render_proof.py
```

That needs `pdftoppm` (poppler-utils). It writes PNGs under `Coloring_Books/Milo_36_Page_Prototype/proof/`, which git ignores. The checklist is `docs/human-review-checklist.md`.

## Test

There is no TypeScript project and no ESLint config.

```bash
make syntax
make test
```

`npm audit` does not apply: there is no `package.json` and no Node dependency. GitHub Actions runs the same checks on push and pull request (`.github/workflows/check.yml`). That workflow does not deploy.

## Publishing

Nothing here is cleared to publish, list, price, or upload. See `HANDOFF.md`.
