# Printer spec questionnaire

Fill-in sheet. Blank answers are not decisions, and the example numbers are not the spec. No price is set. No listing is created.

The current PDF build, if you pass no flags, is US Letter (8.5 × 11 in), bleed 0, gutter 0, no trim marks. That is the file `Milo_Coloring_Book_v3_FULL.pdf`. It is the default so the build stays stable. It is not a printer's order.

A proof with different numbers does not extend the drawings into the bleed. The SVGs are the trim page. Bleed is blank paper. Marks sit outside the bleed. Example only:

```bash
python3 Coloring_Books/Milo_36_Page_Prototype/make_pdf.py --bleed 0.125 --gutter 0.375 --marks --output /tmp/milo-proof.pdf
```

## Interior

| Question | Answer |
| --- | --- |
| Printer (KDP or another shop) | |
| Trim width × height | |
| Bleed (inches per edge) | |
| Gutter / inside margin | |
| Page count. v3 is 37 SVG pages, including the Born to Swim bonus. Is the bonus in the book? | |
| Interior color (these pages are black line on white) | |
| Paper | |
| Binding | |
| Reading order and which page is the first recto | |
| Safe margin. The art test uses 0.5 in. Is that the shop's number? | |
| Fonts. The PDF names Helvetica and Helvetica-Bold and does not embed them. Embed a font you can ship, or leave the base-14 names? | |
| Cover is not in this PDF. Separate cover file, or not yet? | |

## Names, still unset

| Question | Answer |
| --- | --- |
| Title | |
| Subtitle | |
| Imprint. "Little Lantern Press" is only a pending line in the old sprint manifest | |
| ISBN | |
| Price | leave blank until you set it |

## Before a proof is treated as final

- [ ] A person has looked at all 37 v3 pages, not only the preflight.
- [ ] A paper print at the chosen trim has been checked for stroke weight, type size, and the gutter.
- [ ] `python3 Coloring_Books/Milo_36_Page_Prototype/preflight.py` reports no errors for that file. Warnings about unembedded fonts and 0.72pt inner marks are expected until those two choices change.
