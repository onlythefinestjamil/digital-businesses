# Trim size options

Options only. This file does not pick a trim, a bleed, or a printer.

The drawings are an 8.5×11 page. Every build below scales that art onto the trim. It does not paint into the bleed. A shop that needs art in the bleed still needs a later pass.

Add `--front-matter` for a placeholder title page (`[TITLE]`), a copyright page (`[IMPRINT]`, `[YEAR]`, `[RIGHTS LINE]`), and a how-to page. Add `--single-sided` for a blank back after each coloring page. Neither flag is the default 37-page file.

Page counts below are from Amazon KDP Help, "Set Trim Size, Bleed, and Margins," as published for paperbacks and hardcovers. Check the live page before you order anything. Other shops publish their own lists.

| Build | Page size | What it matches | Command |
| --- | --- | --- | --- |
| 8.5×11, no bleed | 8.5×11 in | The default PDF. US Letter. A KDP paperback trim (large trim). Also what a home printer uses. | `python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py` |
| 8×10, outside bleed | 8.125×10.25 in | A KDP paperback trim. Their interior-with-bleed size adds 0.125 in on the outside edge and 0.125 in on the top and bottom, and none on the binding. | `python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py --trim 8x10 --bleed 0.125 --outside-bleed --output /tmp/milo-8x10.pdf` |
| 8.25×11, outside bleed | 8.375×11.25 in | KDP lists 8.25×11 for hardcover, not for paperback. The same outside-bleed math is available here as a sample. | `python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py --trim 8.25x11 --bleed 0.125 --outside-bleed --output /tmp/milo-8.25x11.pdf` |

Bleed on all four edges, plus trim marks, is a different file. KDP's interior does not use that. A shop that asks for full bleed and marks can use `--bleed 0.125 --marks`. That is not selected here.

Preflight for a sample:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/preflight.py --pdf /tmp/milo-8x10.pdf --trim 8x10 --bleed 0.125 --outside-bleed
```
